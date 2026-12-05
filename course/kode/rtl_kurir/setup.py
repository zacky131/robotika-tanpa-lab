from glob import glob

from setuptools import find_packages, setup

package_name = 'rtl_kurir'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer="Muhammad Zacky Asy'ari",
    maintainer_email='zacky131@users.noreply.github.com',
    description='Lab Robotika Tanpa Lab — wasit dan orang lewat untuk proyek Robot Kurir Kampus.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'wasit_kurir = rtl_kurir.wasit_kurir:main',
            'orang_lewat = rtl_kurir.orang_lewat:main',
        ],
    },
)
