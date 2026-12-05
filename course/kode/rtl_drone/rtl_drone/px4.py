"""
Bantuan bicara dengan PX4 lewat uXRCE-DDS (px4_msgs).

Topic PX4 (instance 0, tanpa namespace): /fmu/in/... untuk perintah ke PX4, /fmu/out/... untuk
data dari PX4. Beberapa topic memakai akhiran versi (mis. vehicle_status_v1) sejak PX4 1.16.
"""
from px4_msgs.msg import VehicleCommand
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy

# PX4 mengirim/menerima dengan best effort: pelanggan reliable tidak akan menerima apa-apa.
QOS_PX4 = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT,
                     durability=DurabilityPolicy.TRANSIENT_LOCAL,
                     history=HistoryPolicy.KEEP_LAST, depth=1)

TOPIK = {
    'status': '/fmu/out/vehicle_status_v1',
    'posisi': '/fmu/out/vehicle_local_position_v1',
    'mendarat': '/fmu/out/vehicle_land_detected',
    'perintah': '/fmu/in/vehicle_command',
    'mode_offboard': '/fmu/in/offboard_control_mode',
    'setpoint': '/fmu/in/trajectory_setpoint',
}

NAMA_MODE = {0: 'MANUAL', 1: 'ALTCTL', 2: 'POSCTL', 3: 'AUTO_MISSION', 4: 'AUTO_LOITER',
             5: 'AUTO_RTL', 10: 'ACRO', 12: 'DESCEND', 14: 'OFFBOARD', 15: 'STAB',
             17: 'AUTO_TAKEOFF', 18: 'AUTO_LAND'}

MODE_KUSTOM_OFFBOARD = 6.0      # PX4_CUSTOM_MAIN_MODE_OFFBOARD untuk VEHICLE_CMD_DO_SET_MODE


def waktu_us(node):
    """Cap waktu PX4 (mikrodetik) dari jam node."""
    return node.get_clock().now().nanoseconds // 1000


def perintah(node, kode, param1=0.0, param2=0.0, sistem=1):
    """
    Buat VehicleCommand siap kirim ke PX4.

    `sistem` = MAVLink system ID tujuan. PX4 mengabaikan perintah untuk sistem lain. SITL
    instance N memakai ID N + 1, jadi ambil dari VehicleStatus.system_id, jangan ditebak.
    """
    msg = VehicleCommand()
    msg.timestamp = waktu_us(node)
    msg.command = kode
    msg.param1, msg.param2 = float(param1), float(param2)
    msg.target_system = sistem
    msg.target_component = 1
    msg.source_system = msg.source_component = 1
    msg.from_external = True
    return msg


def nama_mode(nav_state):
    return NAMA_MODE.get(nav_state, f'mode {nav_state}')
