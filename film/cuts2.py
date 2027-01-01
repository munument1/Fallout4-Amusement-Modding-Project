"""The cut list.  Lengths are in bars of four beats of the music; offsets in seconds of game time, negative from the end."""
def shot(cut, bars, en='', chapter='', start=0, rate=1, big=False, up=0):
    return locals()


CUTS = [
    shot('set-dragon', 2, 'Wasteland Coasters', 'Building your own track', big=True),
    shot('connect-prompt', 3, 'Look at a rail and press E', up=145),
    shot('connect-build', 5, 'The track connects itself  ×4', rate=4),
    shot('high-build', 4, 'Stair towers for raised stations', start=3),
    shot('high-walk', 3, 'Up to the platform', start=-5),
]
for key, en in [
    ('wizard', 'Little Wizard'), ('eight', 'Figure Eight 1902'), ('switchback', 'Switchback 1884'),
    ('mouse', 'Mad Molerat'), ('rabbit', 'Double Dip'), ('wolves', 'Twin Wolves'),
    ('cyclone', 'Commonwealth Twister'), ('pretzel', 'Long Haul'),
]:
    CUTS.append(shot('set-' + key, 2, en, 'Ready-made coasters' if key == 'wizard' else '', start=1))
CUTS += [
    shot('chase-dragon', 8, 'Frost Dragon', 'Frost Dragon', start=-13),
    shot('ride-dragon', 9, 'Front row', start=18.5),
    shot('chase-launch', 5, 'Radstorm Launch', 'Radstorm Launch and rail switches'),
    shot('ride-launch', 6, 'Launch rails', start=4),
    shot('switch-on', 2, 'Rail switches', rate=.5),
    shot('switch-wide', 2, 'The passing cart turns the lights on'),
    shot('switch-off', 2, 'And off again', rate=.5),
    shot('ship-out', 3, '360° Swing Ship', 'Swing ship and carousel'),
    shot('ship-out-2', 3),
    shot('ship-in-1', 3, start=1),
    shot('carousel-out', 2, 'Carousel'),
    shot('carousel-out-1', 2),
    shot('carousel-in', 3, start=2),
    shot('drop-out', 1, 'Drop tower', 'Drop tower and Ferris wheels'),
    shot('drop-out-1', 2, start=4.5),
    shot('drop-in', 3, start=6),
    shot('big-out', 2, 'Ferris wheel'),
    shot('wheel-out', 2, 'Rolling car wheel'),
    shot('wheel-in', 2, start=3),
    shot('mono-call', 3, 'All aboard the monorail', 'Monorail', start=-4.7),
    shot('mono-in', 4, 'Seats for three companions and Dogmeat', start=1),
    shot('mono-out', 2),
    shot('mono-out', 3, 'Wasteland Coasters', start=3.1, big=True),
]
