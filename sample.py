"""Sample module for gazeg."""
NAME = 'demo'
TITLE = "already fine"
QUOTED = 'say "hi"'
ESCAPED = 'it\'s here'
RAW = r'\d+'
BLOCK = '''
two lines
'''


def greet(who):
    return f'hello {who}' + ', ' + b'x'.decode()
