from glob import glob

from setuptools import find_packages, setup

package_name = 'rtl_komunikasi'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Berkas launch dan YAML harus didaftarkan agar ikut terpasang
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer="Muhammad Zacky Asy'ari",
    maintainer_email='zacky131@users.noreply.github.com',
    description='Lab Robotika Tanpa Lab — contoh service, action, parameter & launch (Modul 3).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'pemunculan_kura = rtl_komunikasi.pemunculan_kura:main',
            'pencatat_jarak = rtl_komunikasi.pencatat_jarak:main',
            'server_putar = rtl_komunikasi.server_putar:main',
            'klien_putar = rtl_komunikasi.klien_putar:main',
        ],
    },
)
