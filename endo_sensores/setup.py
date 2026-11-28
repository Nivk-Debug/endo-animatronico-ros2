from setuptools import find_packages, setup

package_name = 'endo_sensores'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nick-zh',
    maintainer_email='nichoruizhilkin@gmail.com',
    description='Nodos de sensores del endoesqueleto: detector de movimiento y sensor de sonido.',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'detector_movimiento = endo_sensores.detector_movimiento:main',
            'sensor_sonido = endo_sensores.sensor_sonido:main',
        ],
    },
)
