"""
Modul 5 — robot semu: robot diferensial "di atas kertas", tanpa simulator fisika.

Node ini menerima /cmd_vel, menghitung gerak robot dengan rumus kinematika diferensial,
lalu mengirim tiga hal yang biasanya dikirim robot sungguhan (atau Gazebo, mulai Modul 6):
  - TF  odom -> base_footprint   (posisi robot di dunia)
  - /odom       (nav_msgs/msg/Odometry)
  - /joint_states (sudut kedua roda, agar roda ikut berputar di RViz)

    ros2 launch rtl_tf robot_semu.launch.py
    ros2 run teleop_twist_keyboard teleop_twist_keyboard

Robot berhenti sendiri jika tidak ada /cmd_vel selama `batas_diam` detik.
"""
import math

from geometry_msgs.msg import TransformStamped, Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster


def batasi(nilai, maks):
    return max(-maks, min(maks, nilai))


def quaternion_dari_yaw(yaw):
    """Kembalikan (x, y, z, w) untuk rotasi `yaw` radian terhadap sumbu z."""
    return 0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2)


class RobotSemu(Node):
    def __init__(self):
        super().__init__('robot_semu')
        self.declare_parameter('jari_jari_roda', 0.05)     # m
        self.declare_parameter('jarak_roda', 0.27)         # m, antara pusat roda kiri dan kanan
        self.declare_parameter('kecepatan_maks', 0.5)      # m/s
        self.declare_parameter('belok_maks', 2.0)          # rad/s
        self.declare_parameter('frekuensi', 30.0)          # Hz
        self.declare_parameter('batas_diam', 0.5)          # s tanpa /cmd_vel -> berhenti
        self.declare_parameter('frame_odom', 'odom')
        self.declare_parameter('frame_robot', 'base_footprint')
        self.declare_parameter('sendi_kiri', 'roda_kiri_joint')
        self.declare_parameter('sendi_kanan', 'roda_kanan_joint')
        p = {n: self.get_parameter(n).value for n in (
            'jari_jari_roda', 'jarak_roda', 'kecepatan_maks', 'belok_maks', 'frekuensi',
            'batas_diam', 'frame_odom', 'frame_robot', 'sendi_kiri', 'sendi_kanan')}
        self.p = p

        self.x = self.y = self.yaw = 0.0
        self.sudut_kiri = self.sudut_kanan = 0.0
        self.v = self.w = 0.0
        self.waktu_perintah = self.get_clock().now()
        self.waktu_lalu = self.get_clock().now()

        self.siaran_tf = TransformBroadcaster(self)
        self.pub_odom = self.create_publisher(Odometry, 'odom', 10)
        self.pub_sendi = self.create_publisher(JointState, 'joint_states', 10)
        self.create_subscription(Twist, 'cmd_vel', self.terima_perintah, 10)
        self.create_timer(1.0 / p['frekuensi'], self.langkah)
        self.get_logger().info(
            f"Robot semu siap: roda r={p['jari_jari_roda']} m, jarak roda={p['jarak_roda']} m")

    def terima_perintah(self, msg):
        self.v = batasi(msg.linear.x, self.p['kecepatan_maks'])
        self.w = batasi(msg.angular.z, self.p['belok_maks'])
        self.waktu_perintah = self.get_clock().now()

    def langkah(self):
        sekarang = self.get_clock().now()
        dt = (sekarang - self.waktu_lalu).nanoseconds * 1e-9
        self.waktu_lalu = sekarang
        if (sekarang - self.waktu_perintah).nanoseconds * 1e-9 > self.p['batas_diam']:
            self.v = self.w = 0.0

        # Kinematika diferensial: posisi robot ...
        tengah = self.yaw + self.w * dt / 2
        self.x += self.v * math.cos(tengah) * dt
        self.y += self.v * math.sin(tengah) * dt
        self.yaw = math.atan2(math.sin(self.yaw + self.w * dt), math.cos(self.yaw + self.w * dt))
        # ... dan putaran tiap roda: roda luar menempuh jarak lebih jauh saat berbelok.
        r, setengah = self.p['jari_jari_roda'], self.p['jarak_roda'] / 2
        self.sudut_kiri += (self.v - self.w * setengah) / r * dt
        self.sudut_kanan += (self.v + self.w * setengah) / r * dt

        stempel = sekarang.to_msg()
        q = quaternion_dari_yaw(self.yaw)

        tf = TransformStamped()
        tf.header.stamp = stempel
        tf.header.frame_id = self.p['frame_odom']
        tf.child_frame_id = self.p['frame_robot']
        tf.transform.translation.x = self.x
        tf.transform.translation.y = self.y
        (tf.transform.rotation.x, tf.transform.rotation.y,
         tf.transform.rotation.z, tf.transform.rotation.w) = q
        self.siaran_tf.sendTransform(tf)

        odom = Odometry()
        odom.header = tf.header
        odom.child_frame_id = tf.child_frame_id
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation = tf.transform.rotation
        odom.twist.twist.linear.x = self.v
        odom.twist.twist.angular.z = self.w
        self.pub_odom.publish(odom)

        sendi = JointState()
        sendi.header.stamp = stempel
        sendi.name = [self.p['sendi_kiri'], self.p['sendi_kanan']]
        sendi.position = [self.sudut_kiri, self.sudut_kanan]
        self.pub_sendi.publish(sendi)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(RobotSemu())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
