from glob import glob

from setuptools import find_packages, setup

package_name = 'rtl_visi'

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
    description='Lab Robotika Tanpa Lab — computer vision: warna, ArUco, deteksi objek (Modul 8).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'penyaring_hsv = rtl_visi.penyaring_hsv:main',
            'detektor_penanda = rtl_visi.detektor_penanda:main',
            'detektor_objek = rtl_visi.detektor_objek:main',
            'unduh_model = rtl_visi.unduh_model:main',
            'penggerak_bola = rtl_visi.penggerak_bola:main',
        ],
    },
)
