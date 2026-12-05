"""
Latihan 11 — terbang persegi: lepas landas, kunjungi titik-titik (ENU), kembali, mendarat.

    PEMANASAN ─► MASUK_OFFBOARD ─► NAIK ─► TERBANG (titik 1 → 2 → ...) ─► MENDARAT ─► SELESAI

Titik diberikan dalam ENU relatif titik lepas landas (x timur, y utara) dan diubah ke NED
untuk PX4. Titik berikutnya diambil saat drone berada dalam `toleransi` m dari titik sekarang.

    ros2 run drone_saya terbang_persegi --ros-args -p sisi:=4.0 -p tinggi:=2.5
"""
from enum import Enum
import math

from drone_saya.ned import enu_ke_ned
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
    TERBANG = 4
    MENDARAT = 5
    SELESAI = 6


class TerbangPersegi(Node):
    def __init__(self):
        super().__init__('terbang_persegi')
        for nama, nilai in (('sisi', 4.0), ('tinggi', 2.5), ('toleransi', 0.3)):
            self.declare_parameter(nama, nilai)
        p = lambda nama: self.get_parameter(nama).value  # noqa: E731
        s, self.tinggi, self.toleransi = p('sisi'), p('tinggi'), p('toleransi')
        # TODO 4: daftar titik ENU (x timur, y utara) persegi bersisi s, berlawanan jarum jam,
        #         dimulai ke timur dan diakhiri kembali di (0, 0): empat titik.
        self.titik = [(0.0, 0.0)]
        del s
        self.indeks = 0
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
        self.hitung = 0
        self.create_timer(0.1, self.langkah)

    def ganti(self, baru):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name}')
        self.keadaan, self.hitung = baru, 0

    def kirim_perintah(self, kode, param1=0.0, param2=0.0):
        self.pub_perintah.publish(perintah(self, kode, param1, param2,
                                           sistem=self.status.system_id))

    def kirim_setpoint_enu(self, x, y, z, yaw_enu=0.0):
        """Detak offboard + setpoint posisi, diberikan dalam ENU dan dikirim dalam NED."""
        t = waktu_us(self)
        self.pub_mode.publish(OffboardControlMode(timestamp=t, position=True))
        # TODO 5: ubah (x, y, z) dan yaw_enu ke NED dengan fungsi di ned.py (impor juga
        #         yaw_enu_ke_ned), lalu kirim
        #         TrajectorySetpoint(timestamp=t, position=[n, e, d] (float), velocity=[nan] * 3,
        #         yaw=...). velocity NaN = "tidak diatur": PX4 hanya mengejar posisi.
        del x, y, z, yaw_enu

    def jarak_ke(self, x, y):
        """Jarak mendatar (m) dari posisi drone sekarang ke titik ENU (x, y)."""
        n, e, _ = enu_ke_ned(x, y, 0.0)
        return math.hypot(self.posisi.x - n, self.posisi.y - e)

    def langkah(self):
        if self.status is None or self.posisi is None:
            return
        self.hitung += 1
        armed = self.status.arming_state == VehicleStatus.ARMING_STATE_ARMED
        offboard = self.status.nav_state == VehicleStatus.NAVIGATION_STATE_OFFBOARD

        if self.keadaan in (Keadaan.PEMANASAN, Keadaan.MASUK_OFFBOARD, Keadaan.NAIK):
            self.kirim_setpoint_enu(0.0, 0.0, self.tinggi)
        elif self.keadaan == Keadaan.TERBANG:
            self.kirim_setpoint_enu(*self.titik[self.indeks], self.tinggi)

        if self.keadaan == Keadaan.PEMANASAN and self.hitung >= 10:
            self.ganti(Keadaan.MASUK_OFFBOARD)
        elif self.keadaan == Keadaan.MASUK_OFFBOARD:
            if offboard and armed:
                self.ganti(Keadaan.NAIK)
            elif self.hitung % 10 == 1:
                self.kirim_perintah(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0,
                                    MODE_KUSTOM_OFFBOARD)
                self.kirim_perintah(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
        elif self.keadaan == Keadaan.NAIK and -self.posisi.z > self.tinggi - 0.2:
            self.ganti(Keadaan.TERBANG)
        elif self.keadaan == Keadaan.TERBANG:
            # TODO 6: jika jarak_ke(titik sekarang) < toleransi: catat di log, naikkan indeks.
            #         Setelah titik terakhir: kirim VEHICLE_CMD_NAV_LAND lewat kirim_perintah,
            #         lalu ganti ke MENDARAT.
            pass
        elif self.keadaan == Keadaan.MENDARAT and self.di_darat and not armed:
            self.get_logger().info('Mendarat dan disarm. Selesai.')
            self.ganti(Keadaan.SELESAI)


def main(args=None):
    try:
        rclpy.init(args=args)
        node = TerbangPersegi()
        while rclpy.ok() and node.keadaan != Keadaan.SELESAI:
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
