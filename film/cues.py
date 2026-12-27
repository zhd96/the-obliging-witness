"""Where every shot and line falls, in bars of the score (one bar is 34 frames)."""
BAR = 34
SHOTS = dict(s1=(0, 7), s2=(7, 14.8), s3=(16, 21), s4a=(21, 26), s4b=(26, 32), s4c=(32, 36), s5=(36, 41), s6=(41, 51), s7a=(51, 56), s7b=(56, 64), s7c=(64, 67), s8=(67, 73))
# shot, who speaks ('' for the narrator), from bar, to bar, words. They are the lines of js/film.js, unchanged.
LINES = [
    ('s1', '', .7, 2.9, 'London, the fourteenth of November, 1895.'),
    ('s1', '', 3.3, 5.8, 'In the study of Edmund Harlow, a light is still burning.'),
    ('s2', '', 7.4, 10.2, 'Later that night, the butler takes up his master’s hot milk.'),
    ('s2', 'hob', 11.8, 13.4, 'Sir? You are sitting in the dark.'),
    ('s2', 'hob', 14.25, 14.8, 'Sir!'),
    ('s3', '', 16.4, 18.4, 'On the mantel a clock lies cracked and silent.'),
    ('s3', '', 18.7, 20.7, 'It stopped at twenty past nine.'),
    ('s4a', '', 21.4, 24.4, 'Baker Street, an hour before dawn. The rain has come back.'),
    ('s4b', 'wat', 26.3, 28.0, 'Holmes, it is six in the morning, and pouring.'),
    ('s4b', 'hol', 28.3, 30.7, 'A man is dead, Watson, and they say a clock has named his killer.'),
    ('s4b', 'hol', 31.1, 31.7, 'Cab!'),
    ('s5', '', 36.5, 39.6, 'Across London, to a house where the clock has stopped.'),
    ('s6', 'wat', 41.5, 43.2, 'You have not said a word since Marylebone.'),
    ('s6', 'hol', 43.4, 46.1, 'I am thinking of the clock. I never met a witness so eager to help.'),
    ('s6', 'wat', 46.3, 47.5, 'You doubt a clock, Holmes?'),
    ('s6', 'hol', 47.75, 50.4, 'I doubt everyone, Watson. I see no reason to except the furniture.'),
    ('s7a', '', 51.5, 54.0, 'First light, and the last of the rain.'),
    ('s7b', 'les', 56.3, 58.8, 'You may turn round and go home, Mr Holmes. It was the clockmaker.'),
    ('s7b', 'hol', 59.1, 60.5, 'And how do you know that?'),
    ('s7b', 'les', 60.9, 63.4, 'The clock says so. Twenty past nine, and he has no alibi.'),
    ('s7c', 'hol', 64.6, 66.6, 'Then I should like a word with the clock.'),
]
