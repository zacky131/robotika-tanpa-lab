"""Fungsi bantu pose 2D untuk robot beroda."""
import math


def yaw_dari_quaternion(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


def pose_2d(odom):
    """(x, y, yaw) dari nav_msgs/Odometry."""
    p = odom.pose.pose
    return p.position.x, p.position.y, yaw_dari_quaternion(p.orientation)
