from glob import glob

from setuptools import find_packages, setup

package_name = 'rtl_tf'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer="Muhammad Zacky Asy'ari",
    maintainer_email='zacky131@users.noreply.github.com',
    description='Lab Robotika Tanpa Lab — contoh TF2: robot semu dan pendengar TF (Modul 5).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'robot_semu = rtl_tf.robot_semu:main',
            'pengamat_tf = rtl_tf.pengamat_tf:main',
        ],
    },
)
