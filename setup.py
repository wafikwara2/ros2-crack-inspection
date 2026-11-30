import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'crack_inspection'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Wafik Uddin Wara',
    description='Image-quality-aware crack inspection pipeline for ROS 2',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'image_publisher = crack_inspection.image_publisher:main',
            'quality_checker = crack_inspection.quality_checker:main',
            'detector = crack_inspection.detector:main',
        ],
    },
)
