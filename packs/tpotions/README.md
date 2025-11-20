⚠️ | **This data pack is currently in alpha. Only one potion has been implemented so far, with more planned in the future. While great care is taken to ensure that this pack is functional, always back up your worlds and expect the worst to happen when installing and updating.**
--- | -------------------------------------------------------------------------------

<center>
  
![Potion of Recall Demo](images/tpotions_demo.webp)

</center>

## Features

<details>
<summary>Potion of Recall</summary>

- A consumable potion that teleports the player back to their bed or respawn anchor.
- If the respawn block is either missing or obstructed, the potion teleports the player to world spawn.
- Works across dimensions.
- Cats, dogs, and parrots are teleported as well.
- If riding a mount, the player will be dismounted from it. Mounts will *not* be teleported.
- Obtained from trial chamber vaults and ominous vaults.

</details>

## Compatibility

This data pack follows [Smithed conventions](https://docs.smithed.dev/conventions/) and therefore can be merged with other [Smithed](https://smithed.net/) packs using [Weld](https://weld.smithed.dev/). Currently, this pack only modifies the loot tables for trial chamber vaults and is expected to conflict with any non-Smithed data packs that do the same.

## How to Install / Uninstall

Refer to [the Minecraft Wiki's directions on how to install data packs](https://minecraft.wiki/w/Data_pack#Usage).

If you wish to remove this pack from your world, you may optionally run `/function tpotions:uninstall` to remove any scoreboards, tags, or temporary storage data this pack may have created. Any potions remaining after removing the data pack from your world will persist, but will no longer function when consumed.