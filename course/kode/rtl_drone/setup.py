from setuptools import find_packages, setup

package_name = 'rtl_drone'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer="Muhammad Zacky Asy'ari",
    maintainer_email='zacky131@users.noreply.github.com',
    description='Lab Robotika Tanpa Lab — drone PX4 lewat ROS 2 (Modul 11).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'pemantau_drone = rtl_drone.pemantau_drone:main',
            'lepas_landas = rtl_drone.lepas_landas:main',
            'wasit_drone = rtl_drone.wasit_drone:main',
        ],
    },
)
