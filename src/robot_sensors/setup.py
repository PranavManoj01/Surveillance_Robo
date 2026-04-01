from setuptools import find_packages, setup

package_name = 'robot_sensors'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@email.com',
    description='Camera processing for surveillance robot',
    license='MIT',
    entry_points={
        'console_scripts': [
            'camera_processor = robot_sensors.camera_processor:main',
        ],
    },
)
