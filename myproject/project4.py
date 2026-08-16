import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)

for p in [BASE_DIR, PARENT_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

def run():
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError from exc
    
    if len(sys.argv) == 1:
        sys.argv.append('runserver')
        
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    run()
