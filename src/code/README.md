
# THE KINGS COIN

## Demo
Demo Video: <https://youtu.be/vMj7gOZfMpw>

## GitHub Repository
GitHub Repo: <https://github.com/mkcollege2027/FinalProject.git>

## Youtube Tutorial
Tutorial: <https://youtu.be/WViyCAa6yLI?si=yKCLqrVneHTkrT4R>

## Description
Kings Coin is a 2D adventure game which has been programmed in Python and Pygame. Within the game, the aim is to explore an area, find coins and treasure and evade enemies. The player can run, jump and fight in order to protect themselves from enemies, for example, boars and bees. Health and coin values are shown on screen, alongside items to collect, treasure chests and a game over and reset function.

The project is split up into various files and directories so that each section of the game can be dealt with separately. The central Python file holds the ‘Game’ class which sets up the game, imports resources and the map, and runs the game. It also runs the start and game over screens. The ‘settings.py’ file holds key variables for the game, for example, the screen size and tile size. Additional classes exist to handle the player, enemies, items, level and interface.

Within the ‘graphics’ directory are the graphics for the game. This consists of player, enemy, item and particle graphics together with interface graphics. The game environment is generated using map files which are housed within the ‘data’ directory. These maps have been designed with Tiled and imported into the game using the ‘pytmx’ library. Fonts and further resources are also present in the project.

Ensuring the game was interesting and responsive was an important design element. Various animations are used to illustrate the player running, fighting, jumping and being hit. Furthermore, enemies exhibit their own behaviour. Boars run at the player once they spot them and bees fly to and then try and attack the player. Restricting both the frequency and distance at which enemies can attack ensures that they do not become too much of a threat.

A basic interface is used to show how much health and coins the player has left. Again, items and treasure chests are given to the player as a result of them exploring and further interaction is introduced by means of keys which can then be used to open selected rewards. Finally, both a start and game over screen enable the player to easily reset and start the game without having to exit the program.

Further aspects could be incorporated into the game. Extra levels and settings together with extra enemy varieties, weaponry and fighting animations could all be introduced. In addition, there could be more item types for the player to collect. The artificial intelligence of the enemies could also be enhanced by implementing more sophisticated movement and attack methods. Sound effects and music may also be introduced. Moreover, a main menu with extra functions could be devised. Lastly, a method of storing a player’s game data so that this can be accessed from one game session to the next could be realised.

As a whole, I have been able to further my Python programming knowledge. At the same time, I have learnt about, and explored how to apply, a number of aspects relating to game development – including sprite animation, collision and enemy AI. I have also investigated how to sub-divide a larger programme into sections. In doing so, I have been able to investigate how visual and programming elements can be integrated to form an interactive game.