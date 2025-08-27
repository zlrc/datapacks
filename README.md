# Teleport Potions
A Minecraft data pack that adds new potions that teleport the player to spawn after a long journey. Based off of similarly-named potions from Terraria.

## Table of Contents
* Features
* Compatibility
* How to Install
    * Uninstalling
* Contributing

## Contributing

### Generating Release Builds
```sh
beet build
```

### Generating Test Builds

```sh
beet -p beet-test.json build
```

### Running Tests

#### packtest (in-game command):
```
/test run *:*
```


#### packtest (from a server jar):
```sh
java -Xmx2G -Dpacktest.auto -jar server.jar nogui
```

(note to self: include `-Dpacktest.auto.annotations` flag when running through github actions)


#### pytest:
```sh
uv run pytest
```

changes to pytest insta snapshots can be reviewed like so:
```sh
uv run pytest --insta review
```

(tip: you can omit `uv run` from the commands above if the python virtual environment is already active.)