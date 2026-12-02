# Roundnet Matchmaking

Roundnet Matchmaking builds balanced roundnet sessions: several rounds of 2 vs 2 games where
every player gets a fair share of games, partners and opponents, based on their level, gender and
spectrum preferences.

Version 2.2.2 is the current release. The web app is the primary user interface, with the
shared Python engine providing fair adjusted happiness and reliable level-round matchmaking.

The project has one primary front end and one archived legacy surface:

- **Web app** (`webapp/`): the supported application for phones and computers, deployable on Railway.
- **Legacy desktop app** (`archive/exe_legacy/ui/`): the former Tkinter application, retained only for exceptional maintenance and historical reference.

## Features

- Import players from an Excel file (French or English column names), fill in missing gender or
  level, add or edit players.
- Round preferences: number of rounds, games per round, `balanced` or `level` rounds, `open` or
  `mixed` gender rules.
- Optimization parameters: weight of the least happy players (bottom x%), maximal level gap,
  female level shift, spectrum on/off, preferred pairs forced together for 1 to 4 games, and
  advanced knobs (`extra_parameters`).
- Seed search with live progress and console output.
- Games editor: swap players inside a round, live preview of each player's happiness change,
  detailed happiness breakdown, undo, apply, score history with version restore and forward-preserving rewind.
- Session games view: reorder rounds, show levels, download the games image, the Excel files
  (editable and read-only), the session file and a text report.
- Charts: happiness overview, spectrum analysis, team analysis (partnership and opponent networks).
- Centralized gameplay configuration (`core/gameplay_config.py`) keeps spectrum names/defaults and trigger logic consistent across the engine and web app.

## Release highlights in 2.2.2

- The web app is the main development and runtime target.
- Desktop EXE sources are archived under `archive/exe_legacy/ui/`.
- New documentation maps dependencies, safe-edit rules, and documentation coverage.

The 2.2.1 improvements remain included:

- Unavailable players receive fair adjusted-happiness compensation based on the mean gain of players who played that round.
- Desktop and web charts and scoring consistently show adjusted happiness for partial-participation sessions.
- Level rounds enforce level-gap limits, relax gender constraints only when necessary, and use the closest possible pairing as fallback.
- Level sorting and noisy-placement bonuses are configurable and now have detailed per-player breakdown data.
- Web session reload restores unavailable-player generation rows and preserves legacy-session compatibility.

## Player file format

| Column | Required | Accepted names | Values |
|---|---|---|---|
| Name | yes | `Name`, `Prénom`, `Prénom - First name` | text |
| Surname | yes | `Surname`, `Nom`, `Nom - Surname` | text |
| Gender | yes | `Gender`, `Genre`, `Genre - Gender` | `Male`/`Female`, `M`/`F`, `Masculin`/`Féminin`, `Homme`/`Femme` |
| Level | yes | `Level`, `Niveau`, `Niveau moyen` | number, e.g. 1.0 to 5.0 |
| Prey, Equilibrist, Challenger, Chill, Hunter, Classist | no | `Masochiste` (Prey), `Équilibré` (Equilibrist), `Sadique` (Hunter), `Alchimiste` (Classist) | 0 to 10, blank means 5 |

Players with a missing gender or level are asked for right after the import.

## Web app

### Run it locally

Requirements: Python 3.11+ and Node.js 20.19+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev,web]"

cd webapp/frontend
npm ci
npm run build
cd ../..

uvicorn webapp.server.app:app --port 8000
```

Open http://localhost:8000. On a phone connected to the same network, start uvicorn with
`--host 0.0.0.0` and open `http://<computer-ip>:8000`.

The server is stateless: players, settings, advanced parameters, and recent sessions stay in the
browser unless you export them.

For frontend development with hot reload, run the API and the Vite dev server side by side:

Terminal 1, repo root:
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev,web]"

cd webapp/frontend
npm ci
npm run build
cd ../..

uvicorn webapp.server.app:app --port 8000 --reload   
```
Terminal 2:
```
cd webapp/frontend 
npm run dev                    
```
Then open http://localhost:5173.

The Vite dev server forwards `/api` calls to port 8000.

### Deploy on Railway

1. Create a Railway project from this GitHub repository.
2. Railway picks up `railway.json` and builds the `Dockerfile` (client build, then Python image).
3. No environment variable is needed: the server listens on `$PORT` and `/api/health` is the
   health check.

To check the image locally:

```bash
docker build -t roundnet-matchmaking-web .
docker run --rm -p 8000:8000 roundnet-matchmaking-web
```

### Where data lives

The server stores nothing. Players, settings, advanced parameters and sessions are kept in the
browser (`localStorage`), and every request sends the data it needs. A session can be downloaded
as a `.json` file and loaded again later, on any device. See [docs/WEBAPP.md](docs/WEBAPP.md) for
the architecture and the differences with the desktop app.

## Archived desktop app

The desktop executable is not the primary application or a routine feature-development target.
Its implementation is retained under `archive/exe_legacy/ui/`, while the old active modules
under `ui/main/` and `ui/tabs/` intentionally fail fast with an archive notice.

- Archive source and policy: [docs/EXE_LEGACY_ARCHIVE.md](docs/EXE_LEGACY_ARCHIVE.md)
- Historical desktop build notes: [docs/BUILD_INSTRUCTIONS.md](docs/BUILD_INSTRUCTIONS.md)
- The `roundnet-matchmaking` compatibility entry point reports that the desktop UI is archived;
  use the web app commands above.

## Development

```bash
pytest -q                                  # engine and web API tests
cd webapp/frontend && npm run build        # type check and build the client
```

For a full local web-app stack during development, run the FastAPI server and the Vite dev server
side by side as shown above in the Web app section.

## Repository layout

- `core/`: matchmaking engine, charts, Excel export, JSON session documents.
- `ui/`: legacy compatibility placeholders plus shared webapp preference defaults.
- `archive/exe_legacy/ui/`: archived desktop UI and executable build source.
- `webapp/server/`: FastAPI server used by the web app.
- `webapp/frontend/`: React + TypeScript client.
- `tests/`, `webapp/tests/`: automated tests.
- `docs/`: technical documentation.
