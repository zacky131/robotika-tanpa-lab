from setuptools import find_packages, setup

package_name = 'drone_saya'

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
    maintainer='Nama Kamu',
    maintainer_email='kamu@contoh.id',
    description='Drone saya: misi offboard PX4 dari ROS 2.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'terbang_persegi = drone_saya.terbang_persegi:main',
        ],
    },
)
