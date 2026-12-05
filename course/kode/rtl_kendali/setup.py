from glob import glob

from setuptools import find_packages, setup

package_name = 'rtl_kendali'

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
    description='Lab Robotika Tanpa Lab — sensor, kontrol P/PID, mesin keadaan, wasit (Modul 7).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'pembaca_scan = rtl_kendali.pembaca_scan:main',
            'pembanding_odom = rtl_kendali.pembanding_odom:main',
            'pergi_ke_titik = rtl_kendali.pergi_ke_titik:main',
            'wasit = rtl_kendali.wasit:main',
        ],
    },
)
