"""The cut list of the all-rides film: each of the ten ready-made coasters and every other ride while it runs.
The eight coasters in run() stand in Lightbox (film/coaster_runs.py), everything else is game footage."""
from cuts2 import shot


def run(key, en, chapter=''):
    return [shot(key+'-wide', 3, en, chapter or en, start=.3), shot(key+'-ride', 4)]


CUTS = [
    shot('chase-launch', 3, 'Every Ride Running', 'Every ride running', start=8.6, big=True),
    *run('switchback', 'Switchback 1884'),
    *run('eight', 'Figure Eight 1902'),
    shot('carousel-out-1', 2, 'Carousel', 'Carousel'),
    shot('carousel-in', 2, start=2),
    *run('wizard', 'Little Wizard'),
    *run('mouse', 'Mad Molerat'),
    shot('drop-in', 2, 'Drop Tower', 'Drop Tower', start=.8),
    shot('drop-in', 2, start=8.7),
    shot('drop-out-1', 2, start=5.2),
    *run('rabbit', 'Double Dip'),
    *run('wolves', 'Twin Wolves'),
    shot('big-out', 3, 'Ferris Wheel', 'Ferris Wheel'),
    shot('wheel-out', 3, 'Rolling Car Wheel', 'Rolling Car Wheel'),
    shot('wheel-in', 3, start=3),
    *run('pretzel', 'Long Haul'),
    *run('cyclone', 'Commonwealth Twister'),
    shot('ship-out-1', 2, '360° Swing Ship', '360° Swing Ship'),
    shot('ship-in-1', 3, start=1),
    shot('ship-out-2', 3),
    shot('mono-out', 3, 'Monorail', 'Monorail', start=4),
    shot('chase-launch', 3, 'Radstorm Launch', 'Radstorm Launch', start=.4),
    shot('ride-launch', 4, start=7.3),
    shot('chase-dragon', 4, 'Frost Dragon', 'Frost Dragon', start=27.4),
    shot('ride-dragon', 5, start=19.6),
    shot('big-out', 2, 'Wasteland Coasters', start=2.5, big=True),
]
