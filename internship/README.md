# Amazon WebScrapper
> An Amazon webscrapper to fetch

## Important files
- client_secret.json
- .env
> Make sure they are in next to the launcher file if running using python or the executable if running through the exe

## How to use

### Using [uv](https://github.com/astral-sh/uv)
```sh
uv sync
uv run launcher.py
```

### Using pip
> Preferable use a virtual env
```sh
pip install -r requirements.txt
python launcher.py
```

## Convert to executable
> Activate virtual environment before use if using one
```sh
pyinstaller --onefile launcher.py
```

## Allow execution on mac
```sh
cd <where folder is kept>
xattr -d com.apple.quarantine ./launcher
chmod +x ./launcher
```
