#BACKUP APP IN CASE I DON'T FINISH THE SURVIVAL ONE
#this is a map generator, you can save and load apps and control some of the data as well. Using pygame and TKINTER
#========================================================

#NOT FUCKING WORKING!


import random, time, pygame
pygame.init()
WIDTH, HEIGHT = 800, 800
map = []
running = True
display = pygame.display.set_mode((WIDTH, HEIGHT))

def percent(value):
  return random.random() *100 <= value

def set_cell(x, y, value):
  global map
  map[y][x] = value
def get(x, y):
  global map
  try:
    return map[y][x]
  except IndexError:
    return "_"
def is_land(x, y):
  return get(x,y) == "X"



def get_adjacent(x,y):
  global map
  running_total = 0

  if is_land(x+1,y):
    running_total+=1
  if is_land(x-1,y):
    running_total+=1
  if is_land(x,y+1):
    running_total+=1
  if is_land(x,y-1):
    running_total+=1
    
  if is_land(x+1,y+1):
    running_total+=1
  if is_land(x+1,y-1):
    running_total+=1
  if is_land(x-1,y+1):
    running_total+=1
  if is_land(x-1,y-1):
    running_total+=1
  
  return running_total

def get_distance(x1, y1, x2, y2):
  return abs(x1-x2) + abs(y1-y2)

def get_distance_to_water(x, y):
  global map
  distances = []

  for map_y in range(len(map)):
    for map_x in range(len(y)):
      if get(map_x, map_y) == "X":
        continue
      elif get(map_x, map_y) == "_":
        distances.append(get_distance(x,y, map_x,map_y))
      else:
        raise Exception(" :( ")
  return min(distances)
      

def generate_land_masses(G_HEIGHT, G_WIDTH, land, continent):
  #_ = ocean, X = land
  global map
  map = [["_"]*G_HEIGHT] *G_WIDTH

  for y in range(len(map)):
    for x in range(len(map[y])):
      this_cell = map[y][x]
      if percent(land):
        set_cell(x, y, "X")
      if percent(get_adjacent(x, y) *continent):
        set_cell(x, y, "X")
        
def render_map():
  global map, WIDTH, HEIGHT

  for y in range(len(map)):
    for x in range(len(map[y])):
      radius = WIDTH / grid_width
      cx, cy = x*radius, y*radius
      if get(x,y) == "_":
        pygame.draw.circle(display, (0,10,200), (cx, cy), radius)  #... change this to make it rectangles.
      else:
        pygame.draw.circle(display, (0,200,0), (cx, cy), radius)
      

def quit_check():
  global running
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
      pygame.quit()
      

grid_width, grid_height, land_chance, continent_factor = 10,10,40,0.5

if __name__ == "__main__":
  generate_land_masses(grid_width, grid_height, land_chance, continent_factor)
  
  for row in map:
    for cell in row:
      print(cell, end=" ")
    print()

  print()
  print(map)

  
  render_map()
  while running:
    quit_check()
    pygame.display.update()
  #generate_terrain()
  #generate_biomes()
