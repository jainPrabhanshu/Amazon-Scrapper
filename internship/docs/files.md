# Files
> Files created or used as intermediate storage between each session

## Contents
- Contains the API secrets to the amazon seller API
  - .env
    - Actual .env file
    - Must be in the gitignore file
  - .env.example
    - an example file to follow
- List of files to not include in the git repo
  - .gitignore
- ranking intermediate files
  - buybox.txt
  - buybox.txt.bak
  - buybox_bogus.txt
- Repeatedly accessed data
  - final_data.txt
  - parent_child_mapping.txt
- ranking intermediate files
  - ranking.txt
  - ranking.txt.bak
- ranking_no_history intermediate files
  - ranking_no_history.txt
  - ranking_no_history.txt.bak
  - ranking_no_history_bogus.csv
  - ranking_no_history_bogus.txt
- Google login credentials - MUST BE IN GITIGNORE
  - token.pickle
- Google API access - MUST BE IN GITIGNORE
  - client_secret.json
- Important metadata files
  - uv.lock
  - .python-version
  - README.md
  - pyproject.toml
