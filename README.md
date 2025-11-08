## Packs in this Repository
- [Advance Your Health!](./packs/advance_your_health)
- [Teleport Potions](./packs/tpotions)

## Contributing

### Prerequisites
* [uv](https://docs.astral.sh/uv/)
* [git](https://git-scm.com/install/)
* a code editor

### Setup Overview

```sh
# Clone your fork of the repository and open it from the command line
git clone ...
cd datapacks

# Install project dependencies
uv sync

# Create a Python virtual environment
uv venv

# Activate the virtual environment (this step is handled automatically by some code editors)
source .venv/Scripts/activate
```

### Build Commands
Command                | Description
---------------------- | -----------
`beet create PACK_ID`  | Create a new pack named `PACK_ID` under the `packs` directory. Boilerplate included. 
`beet build`           | Generate release builds for every pack in the repository.
`beet dev [PACK_ID]`   | Generate a test build for `PACK_ID` (or every pack in the repo if `PACK_ID` is omitted).
`beet link --data-pack DIRECTORY` | Link builds to a `datapacks` directory.

### Running Tests

#### ...in-game (via packtest):
```
/test run *:*
```


#### ...from a server jar (via packtest):
```sh
java -Xmx2G -Dpacktest.auto -jar server.jar nogui
```

(note to self: include `-Dpacktest.auto.annotations` flag when running through github actions)


#### ...on Python code (via pytest):
```sh
uv run pytest
```

changes to pytest insta snapshots can be reviewed like so:
```sh
uv run pytest --insta review
```

(tip: you can omit `uv run` from the commands above if the python virtual environment is already active.)