#BACKUP APP IN CASE I DON'T FINISH THE SURVIVAL ONE
#this is a map generator, you can save and load apps
#========================================================


import random, time, pygame
pygame.init()
WIDTH, HEIGHT = 800, 800
G_WIDTH, G_HEIGHT = 100, 100  #the dimensions of the grid

display = pygame.display.set_mode((WIDTH, HEIGHT))
