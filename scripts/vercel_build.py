"""Prepare the production database during a Vercel build, never per request."""
import os
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    if env.get('VERCEL_ENV') != 'production':
        raise SystemExit('Run this database build only in Vercel Production.')
    if env.get('DB_ENGINE') != 'django.db.backends.postgresql':
        raise SystemExit('Configure PostgreSQL before running the production build.')
    # Supabase session pooler supports migrations over IPv4. Runtime keeps 6543.
    if env.get('DB_HOST', '').endswith('.pooler.supabase.com'):
        env['DB_PORT'] = '5432'
        env['DB_TRANSACTION_POOLER'] = 'False'
    for command in ('migrate', 'collectstatic'):
        subprocess.run(
            [sys.executable, str(root / 'manage.py'), command, '--noinput'],
            cwd=root, env=env, check=True,
        )


if __name__ == '__main__':
    main()
