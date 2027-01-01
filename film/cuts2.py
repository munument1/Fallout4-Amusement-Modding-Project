"""The cut list of the introduction.  Lengths are in bars of four beats of the music; offsets in seconds of game time, negative from the end."""
def shot(cut, bars, en='', chapter='', start=0, rate=1, big=False, up=0):
    return locals()


CUTS = [
    # the fastest stretch first, from the front row
    shot('ride-dragon', 2, 'Wasteland Coasters', 'Front row', start=21.7, big=True),
    shot('ride-dragon', 5, start=24.81),
    shot('chase-launch', 2, start=8.3),
    shot('ride-launch', 3, start=8.9),
    shot('connect-prompt', 2, 'Look at a rail and press E', 'Building your own track', start=1.7, up=145),
    shot('connect-build', 4, 'The track connects itself  ×5', rate=5),
    shot('high-build', 2, 'Stair towers for raised stations', start=6),
    shot('high-walk', 2, 'Up to the platform', start=-4),
]
# five of the ten: in the recordings of the others, rails of the coaster filmed before them were still standing
for key, en in [
    ('wizard', 'Little Wizard'), ('eight', 'Figure Eight 1902'), ('switchback', 'Switchback 1884'),
    ('mouse', 'Mad Molerat'), ('rabbit', 'Double Dip'),
]:
    CUTS.append(shot('set-' + key, 1, en, 'Ten ready-made coasters' if key == 'wizard' else '', start=1.5))
CUTS += [
    shot('board-wizard', 3, 'Use the cart to get on', start=.7),
    shot('board-wizard', 3, start=14.3),
    shot('chase-dragon', 2, 'Frost Dragon', 'Frost Dragon and Radstorm Launch', start=18),
    shot('ride-dragon', 3, start=11.2),
    shot('chase-dragon', 4, 'It waits at the edge, then drops', start=-6.4),
    shot('chase-launch', 2, 'Radstorm Launch'),
    shot('ride-launch', 5, 'Launch rails'),
    shot('chase-launch', 2, start=9.4),
    shot('switch-on', 1, 'Rail switches', 'Rail switches', rate=.5),
    shot('switch-wide', 2, 'The passing cart turns the lights on'),
    shot('switch-off', 1, 'And off again', rate=.5),
    shot('ship-out', 2, '360° Swing Ship', 'Swing ship and carousel'),
    shot('ship-out-2', 1),
    shot('ship-in-1', 4, start=.9),
    shot('ship-out-1', 1, start=1),
    shot('carousel-out', 1, 'Carousel', start=.5),
    shot('carousel-out-1', 2, start=1.5),
    shot('carousel-in', 3, start=2),
    shot('drop-out', 1, 'Drop tower', 'Drop tower and Ferris wheels'),
    shot('drop-out-1', 1, start=6),
    shot('drop-in', 3, start=8),
    shot('big-out', 2, 'Ferris wheel'),
    shot('wheel-out', 2, 'Rolling car wheel'),
    shot('wheel-in', 5, start=1),
    shot('vault-hall', 3, 'A monorail for Vault 88', 'Monorail in Vault 88', start=3),
    shot('vault-call', 2, 'Call a car from the panel', start=3.4),
    shot('vault-in', 5, 'Seats for three companions and Dogmeat', start=7),
    shot('vault-low', 2),
    shot('vault-balcony', 1),
    shot('vault-along', 2, start=4),
    # the last round
    shot('ride-launch', 2, start=5.8),
    shot('carousel-out-2', 1),
    shot('ride-dragon', 2, start=29.8),
    shot('chase-dragon', 1, start=-1.7),
    shot('wheel-out', 1, start=5),
    shot('set-rabbit', 2, 'Wasteland Coasters', big=True),
]
