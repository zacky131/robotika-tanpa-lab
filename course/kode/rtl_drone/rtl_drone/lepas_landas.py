"""
Modul 11 — contoh offboard: lepas landas ke ketinggian tertentu, melayang, lalu mendarat.

    PEMANASAN ──(1 s setpoint)──► MASUK_OFFBOARD ──(mode OFFBOARD + armed)──► NAIK
       NAIK ──(tinggi tercapai)──► MELAYANG ──(waktu habis)──► MENDARAT ──(di darat)──► SELESAI

Aturan offboard PX4:
- Kirim OffboardControlMode (+ setpoint) terus-menerus, minimal 2 Hz. Berhenti mengirim lebih
  dari ±0,5 s dan PX4 masuk failsafe (biasanya mendarat atau kembali ke titik awal).
- Setpoint harus sudah mengalir SEBELUM meminta mode OFFBOARD; jika tidak, PX4 menolak.

    ros2 run rtl_drone lepas_landas --ros-args -p tinggi:=2.5
"""
from enum import Enum

from px4_msgs.msg import (OffboardControlMode, TrajectorySetpoint, VehicleCommand,
                          VehicleLandDetected, VehicleLocalPosition, VehicleStatus)
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rtl_drone.px4 import MODE_KUSTOM_OFFBOARD, perintah, QOS_PX4, TOPIK, waktu_us


class Keadaan(Enum):
    PEMANASAN = 1
    MASUK_OFFBOARD = 2
    NAIK = 3
    MELAYANG = 4
    MENDARAT = 5
    SELESAI = 6


class LepasLandas(Node):
    def __init__(self):
        super().__init__('lepas_landas')
        self.declare_parameter('tinggi', 2.5)            # m di atas titik lepas landas
        self.declare_parameter('lama_melayang', 5.0)     # s
        self.tinggi = self.get_parameter('tinggi').value
        self.status = self.posisi = None
        self.di_darat = True
        self.pub_mode = self.create_publisher(OffboardControlMode, TOPIK['mode_offboard'],
                                              QOS_PX4)
        self.pub_setpoint = self.create_publisher(TrajectorySetpoint, TOPIK['setpoint'], QOS_PX4)
        self.pub_perintah = self.create_publisher(VehicleCommand, TOPIK['perintah'], QOS_PX4)
        self.create_subscription(VehicleStatus, TOPIK['status'],
                                 lambda m: setattr(self, 'status', m), QOS_PX4)
        self.create_subscription(VehicleLocalPosition, TOPIK['posisi'],
                                 lambda m: setattr(self, 'posisi', m), QOS_PX4)
        self.create_subscription(VehicleLandDetected, TOPIK['mendarat'],
                                 lambda m: setattr(self, 'di_darat', m.landed), QOS_PX4)
        self.keadaan = Keadaan.PEMANASAN
        self.hitung = 0                                  # langkah 10 Hz dalam keadaan ini
        self.create_timer(0.1, self.langkah)

    def ganti(self, baru):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name}')
        self.keadaan, self.hitung = baru, 0

    def kirim_perintah(self, kode, param1=0.0, param2=0.0):
        self.pub_perintah.publish(perintah(self, kode, param1, param2,
                                           sistem=self.status.system_id))

    def kirim_setpoint(self, x, y, z, yaw=0.0):
        """Detak offboard + setpoint posisi NED. Dipanggil setiap langkah (10 Hz)."""
        t = waktu_us(self)
        self.pub_mode.publish(OffboardControlMode(timestamp=t, position=True))
        self.pub_setpoint.publish(TrajectorySetpoint(
            timestamp=t, position=[float(x), float(y), float(z)],
            velocity=[float('nan')] * 3, yaw=float(yaw)))

    def langkah(self):
        if self.status is None or self.posisi is None:
            return
        self.hitung += 1
        armed = self.status.arming_state == VehicleStatus.ARMING_STATE_ARMED
        offboard = self.status.nav_state == VehicleStatus.NAVIGATION_STATE_OFFBOARD

        if self.keadaan in (Keadaan.PEMANASAN, Keadaan.MASUK_OFFBOARD, Keadaan.NAIK,
                            Keadaan.MELAYANG):
            self.kirim_setpoint(0.0, 0.0, -self.tinggi)  # NED: z negatif = di atas

        if self.keadaan == Keadaan.PEMANASAN and self.hitung >= 10:
            self.ganti(Keadaan.MASUK_OFFBOARD)
        elif self.keadaan == Keadaan.MASUK_OFFBOARD:
            if offboard and armed:
                self.ganti(Keadaan.NAIK)
            elif self.hitung % 10 == 1:                  # minta ulang tiap 1 s sampai diterima
                self.kirim_perintah(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0,
                                    MODE_KUSTOM_OFFBOARD)
                self.kirim_perintah(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
        elif self.keadaan == Keadaan.NAIK and -self.posisi.z > self.tinggi - 0.2:
            self.ganti(Keadaan.MELAYANG)
        elif self.keadaan == Keadaan.MELAYANG and \
                self.hitung >= 10 * self.get_parameter('lama_melayang').value:
            self.kirim_perintah(VehicleCommand.VEHICLE_CMD_NAV_LAND)
            self.ganti(Keadaan.MENDARAT)
        elif self.keadaan == Keadaan.MENDARAT and self.di_darat and not armed:
            self.get_logger().info('Mendarat dan disarm. Selesai.')
            self.ganti(Keadaan.SELESAI)


def main(args=None):
    try:
        rclpy.init(args=args)
        node = LepasLandas()
        while rclpy.ok() and node.keadaan != Keadaan.SELESAI:
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
