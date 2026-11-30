import random, time, subprocess, os #import rich and use before its too late
#remember 1440 minutes per day so 144 turns per day. Also here is the Unicode dot point symbol: •

# ZERO AI WAS USED IN THE CREATION, IDEA OR CODING OR ANY OTHER STAGE OF THIS ENTIRE PROJECT AT ALL, NOT BUG FIXING OR ANYTHING. IT IS ALL ENTIRELY MY WORK.

#------------------------------------------------
def cls():
  subprocess.run('cls' if os.name == "nt" else "clear", shell=True)
  
def chance(percent):
  return (random.random *100 <= percent)

def dice(x):
  return random.randint(1, x+1)

def between(x, minimum, maximum):
  return minimum <= x <= maximum
  
def cap(x, minimum, maximum):
  return min(max(x, minimum), maximum)

def debug_print(x):
  print(f"debug message //  {x}")

def avg(a):
  return sum(a) / len(a)
#------------------------------------------------

class Weather:
  def __init__(self):
    self.current_cloudiness = "clear"
    self.air_temperature = 0    #20 lower than celsius
    self.wind = 0 #lowers temperature, and also can make the player get windburn or something like that. 0/20 scale maybeeeeee
    self.precipitation = 0
    self.time = 36 #144 10 minute runs turns in a day. so 0 = 0:00   12:00 midday would be 72. 8:00am = 48. game starts at 6:00am so 36.
    self.cloudiness_modifiers = {
      "clear":5, #different cloudiness have different rain chance
      "cloudy":-5,
      "very cloudy":-9,
      "slightly cloudy":-2,
      "very sunny":9
    }
    self.time_rounded_temporary = round(self.time/14.4) #this thing converts the time number into a number from 1-10 to make it easier to describe things
    self.time_temperature_modifiers = {1:-5,2:-2,3:1,4:3,5:5,6:4,7:2,8:0,9:-2,10:-3,}   #this is to calculate the change to the temperature for the time of day
    
  def update(self, time):
    #this represents 10 minutes. How the weather changes over the course of 10 minutes!!!
    for i in range(time):
      self.time_rounded_temporary = round(self.time/14.4) #...

      if self.precipitation > 50*locations[player.location].weather[2]:
        self.precipitation += random.uniform(-1.2, 1)
      else:
        self.precipitation += random.uniform(-1,1.2)

      if random.random() < 0.011:
        self.current_cloudiness = random.choice(list(self.cloudiness_modifiers.keys()))
    
  def calculate_air_temp(self):
    t_x = self.air_temperature
    t_x += self.cloudiness_modifiers[self.current_cloudiness] #weather modifier
    t_x -= self.wind//2
    t_x += locations[player.location].weather[0]
    return t_x
    
  def is_day(self):
    return 36 <= self.time <= 120

  def is_raining(self):
    return bool(self.precipitation > 50)
    
  def write_description(self):
    description = []
    description.append(f"The time is {self.calculate_time_string()}")

    description.append(f"The temperature is {self.calculate_air_temp() +20} degrees{" and it is raining" if self.precipitation >= 50 else ""}. The weather is {self.current_cloudiness} and wind is {self.wind}kmh {random.choice(["easterly", "westwardly", "north", "south"])}") #... make better
    for item in description:
      print(item, end=". ")

  def calculate_time_string(self):
    """utility function that converts the time number into a 6:30 aah thing"""
    hour_t = self.time//6
    minute_t = self.time % 6
    return (f"{hour_t}:{minute_t}0")

#===============================================

class Player:
  def __init__(self):
    self.location = "Southern grasslands" 
    self.inventory = [] #list of objects
    self.items_worn = [Item("T-shirt"),   #notation. First letter is capped all else not
                       Item("Jacket"),
                       Item("Shorts"),
                       Item("Briefs")]
    #=======
    self.stamina = 100
    self.stamina_max = 100
    self.energy = 100
    
    self.hunger = 100
    self.wakefulness = 100
    self.thirst = 100
    
    self.temperature = 50
    self.target_temperature = 50

    self.dirt = 0 #some actions increase, washing decreases

    self.pain = 0
    self.dexterity_penalty = 0
    self.general_penalty = 0
    self.movement_penalty = 0
    
    self.status_effects = [] #various symptoms and illnesses and effects like wet, cold, shivering, zombie infection, food poisoning. As tuples with different meanings of the other sections of the tuple for each effect. Also contains nausea, cough, and the rest brooo
    # [["wet", 3]] wetness has a minimum, caused by wet clothing, wet items on the extremities cause less than torso???
    #[["cough"], 4] cough has a minimum, caused by the things causing it. Cough causes some penalties, reduces your mood, etc
    self.limbs = dict(head = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0}, 
                      thorax = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      abdomen = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      pelvis = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      left_leg = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      right_leg = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      right_arm = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},
                      left_arm = {"health":100, "skin":100, "bleeding":0, "germs":0, "pain":0},)   #health, skin integrity, bleeding, germs, pain (acts like minimum pain)
                      
    self.insulation = self.calculate_insulation()
    
  def update_stats(self, time):
    for i in range(time):
      self.set_status_effects() #this works out the status effects
      
      self.set_static_stats()
      self.resolve_status_effects() #this can change static_stats which is why it is here
      
      self.resolve_wound_effects() #like germs, bleeding, damage to limbs
      
      self.change_dynamic_stats()
      
      self.cap_values()
      self.remove_destroyed_clothing()

  def set_static_stats(self):
    """temperature, pain, dex penalty, mov penalty, general penalty, """
    #temperature
    self.insulation = self.calculate_insulation()
    self.target_temperature = 50 + (self.insulation + weather.calculate_air_temp())
    #----------------------
    #then energy
    self.energy = 100
    t_x = avg([self.hunger, self.thirst, self.wakefulness])
    self.energy = round(avg([t_x,100]))
    
    #----------------------
    #then we have pain (also represents discomfort)
    self.pain -= 1
    t_x = self.calculate_minimum_pain()
    if self.pain < t_x:
      self.pain = t_x
    del t_x
    #-----------------------
    self.stamina_max = avg([100, 100-self.calculate_penalty("movement")])



  def set_status_effects(self):
    """add new status effects, remove status effects that have expired."""
    """IMPORTANT: Sweep through status effects to see which ones need to be removed. Status effects that need to be removed are ones where index 1
    of the tuple is 0 (index 1 always means the level of the effect) Also some status effects need to be removed if nothing is causing them etc.
    Basically, for each one that is like that, check to see if something is causing it (number in the caus hashmap is positive) else remove"""

    #---------      set up causes for status effects that require a cause ()
    causing = dict(dehydrated=0,starving=0) #used to clarify how many things are causing this
    if between(self.thirst, 0,20):
      causing["dehydrated"] += 1

    #-------------  for each status effect that requires a cause, check if it is being caused 

    if "dehydrated" in self.list_status_effects():
      self.SetEffect("dehydrated", 1, causing["dehydrated"])
    else:
      self.status_effects.append(["dehydrated", causing["dehydrated"]])

    #----------- now remove all of the effects that have nothing

    new_list = self.status_effects[:]   #apparently this is better than .copy()
    for effect in self.status_effects:
      if effect[1] > 0:
        new_list.append(effect)
    self.status_effects = new_list[:]
    del new_list  #maybe its just my inner C++ but this has to save memory right?
      

    



  def resolve_status_effects(self):
    """this one resolves the effects of status effects and their countdown etc"""
    #===============================================================================
    #energy boost status effect
    if self.effect("energy boost"):    #if energy boost in status effects
      self.stamina_max = 110
      self.energy += 10
      self.status_effects[self.list_status_effects.index("energy boost")][1] #...
    if self.effect("dehydrated"):
      pass
       
  def change_dynamic_stats(self):
    #----------------             degrade hunger, thirst, wakefulness
    self.hunger  -= 0.1
    self.thirst -= 0.1
    self.wakefulness -= 0.05
    #---------------              stamina
    self.stamina += self.calculate_stamina_recovery()  #energy is determined by hunger, thirst and wakefulness. Ranges from 0-100 which translates to +1 to +8
    #-------------                 temperature now approaches target temperature, by a scaled amount
    scale = max(abs(self.target_temperature - self.temperature)//10, 1)
    if self.target_temperature < self.temperature:
      self.temperature -= scale
    elif self.target_temperature > self.temperature:
      self.temperature += scale
    


    
  def resolve_wound_effects(self):
    pass
  def remove_destroyed_clothing(self):
    pass

  def cap_values(self):
    self.hunger = cap(self.hunger, 0, 150) #hunger above 100 gives you nausea and speeds up the loss of hunger because u r full
    self.thirst = cap(self.thirst, 0, 100)
    self.dirt = cap(self.dirt, 0, 100)
    self.wakefulness = cap(self.wakefulness, 0, 110)
    self.stamina = cap(self.stamina, 0, self.stamina_max)
    self.energy = cap(self.energy, 0, 100)
  
  def calculate_insulation(self):
    temporary = 0
    for item in self.items_worn:
      temporary += item.wear_effects[1]
    return temporary
    
  def calculate_minimum_pain(self):
    #adds all of the pain in each limb together.
    x = 0
    for limb in self.limbs.keys():
      x += self.limbs[limb]["pain"]
    return x
    
  def list_status_effects(self):
    t_x = []
    for each in self.status_effects:
      t_x.append(each[0])  #because the first point in the list is the name of the status effect, all other data is unique to each status effect possibly
    return t_x
    
  def calculate_penalty(self, type):
    match type:
      case "movement":
        return self.general_penalty + self.movement_penalty
      case "dexterity":
        return self.general_penalty + self.dexterity_penalty
      case _:
        raise Exception("The calculation of the penalty input in the code is not a valid input. Line 167")
        
  def calculate_stamina_recovery(self):
    """calculates by how much stamina should rise every turn"""
    #=========================================
    integer = self.energy/(100/8)
    return integer
  
  def GetEffect(self, effect, number):
    """allows you to access different positions in the tuple which represents any status effect in self.status_effects"""
    return self.status_effects[self.list_status_effects().index(effect)][number]
  
  def SetEffect(self, effect, number, value):
    self.status_effects[self.list_status_effects().index(effect)][number] = value

  def effect(self, effect):
    return effect in self.list_status_effects()
    
  def write_description(self):
    description = []
    description.append(f"hunger = {round(self.hunger)} \n thirst = {round(self.thirst)} \n temperature = {self.temperature}->{self.target_temperature} \n energy = {self.energy}")
    for item in description:
      print(item)

#==============================

class Location:
  """this is the thing that will track each location's items, landmarks, name, animal and plant species, zombie population temperature, description, map position etc"""
  def __init__(self, name):
    self.name = name
    self.items = [] #items dropped on the floor ; like sticks, rocks, tools list of objects? (track possible interactions and also damage done, rotten? etc)
    self.landmarks = [] #things like campfires, tents, trees, bushes, boulders, furniture etc list of objects?? (class will track possible interactions)
    self.beasts = [] #these are all of the animals and beasts. List of objects
    match self.name:
      case "Southern grasslands":
        self.flora = {3:("grass tuft"), 2:("shrub"), 1:("kaju root"), 0:()}   #name and population. 1-3, 3 is common, 2 is kinda rare, 1 is very rare and 0 might be 1 in 4000 games you might see it you know
        self.fauna = {3:("rabbit"), 2:("seagull"), 1:("grass snake"), 0:()}
        self.items_to_forage = {3:("twig", "stone"), 2:("stick", "dry leaves"), 1:("leaves"), 0:()} #this is things that can be found like rocks, sticks, etc.
        self.ground = ("dirt", "dry grass")
        self.zombie_population = 1 #!!!!!MEANS THAT THERE IS A 1% OF ENCOUNTERING A ZOMBIE EVERY 144 TURNS SO IN OTHER WORDS 0.01/144 CHANCE PER TURN!!!!!
        self.weather = (5, 1.5, 0.8)    #temperature add / wind multiplier / precipitation multiplier
        self.type = "outdoors"
        self.direction = dict(north=("Northern grasslands", 2))  #The second element is the amount of turns it takes to travel in that direction
        self.description = "You are standing in a sweeping grassy plain, tufts of dried grass rise out of the dry infertile soil, occasional shrubs dot the landscape."
        self.distant_description = "a sweeping field"

      case "Northern grasslands":
        self.flora = {3:("grass tuft", "shrub"), 2:(), 1:("small tree", "berry bush"), 0:()}
        self.fauna = {3:("rabbit"),2:("grass snake"),1:(), 0:()}
        self.items_to_forage = {3:("twig", "stone"),2:("stick", "dry leaves"),1:("leaves", "wood", "large rock"), 0:()}
        self.ground = ("dirt", "dry grass")
        self.zombie_population = 3
        self.weather = (3, 1.2, 0.9)
        self.type = "outdoors"
        self.direction = dict(north=("Town", 3), northwest=("Western woods", 2), northeast=("Eastern forest", 2),south=("Southern grasslands", 2))
        self.description = "You are standing in a grassy meadow area"
        self.distant_description = "a grassy meadow"

      case "Western woods":
        self.flora = {3:("small tree", "small tree", "bush", "tree", "shrub"),
                      2:("grass tuft", "berry bush", "mushroom patch", "snakegrass"),
                      1:("apple tree"),
                      0:()}
        
        self.fauna = {
          3:("rabbit", "bird"),
          2:("deer", "wolf", "boar"),
          1:("bear"),
          0:(),}
        
        self.items_to_forage = {
          3:("twig", "twig", "stone", "stick", "dry leaves", "leaves"),
          2:("wood", "large rock"),
          1:(),
          0:(),}
        
        self.ground = ("dirt", "leaves", "dry leaves")
        self.zombie_population = 7
        self.weather = (2, 0.9, 1)
        self.type = "outdoors"
        self.direction = dict(
          north=(),
          south=(("Northern grasslands", 2)), #...
          west=(("Town", 2)),
        
        )
        self.description = "You are standing in a quiet woods, birds are chirping in the trees."
        self.distant_description = "a temperate buzzing forest"
      case "Eastern forest":
        pass
      case "Town":
        pass
        
  def write_description(self):
    description = []
    description.append(self.description)
    for item in description:
      print(item)
    return description
        
#==========================

class Beast:
  """this will track the type of animal, and the health, blood, stamina, anger, etc.only tracks animals that are near the player"""
  def __init__(self, type):
    self.type = type
    match self.type:
      case "basic zombie":
       pass

#==========================

class Item:
  def __init__(self, type):
    self.type = type
    self.properties = []
    match self.type:
    
      case "T-shirt":
        self.properties = ("wearable") #properties are things like weapon, throwable, edible, wearable, etc.
        self.integrity = 10 #this is how much damage through attacks or injuries to those body parts it can take
        self.wear_effects = (0, 2, ("thorax", "abdomen"))  #armour, insulation, body parts
        self.description = "A T-shirt"
        self.effects = [] #things like wet, dirty.   (("wet",4))   #the wetness is the second one, it will slowly go down unless raining. Wet reduces temperature
      case "Shorts":
        self.properties = ("wearable")
        self.integrity = 8
        self.wear_effects = (0, 1, ("pelvis"))
        self.effects = []
        self.description = "A pair of shorts"
      case "Briefs":
        self.properties = ("wearable")
        self.integrity = 4
        self.wear_effects = (0, 0, ("pelvis"))
        self.effects = []
        self.description = "A pair of briefs"
      case "Jacket":
        self.properties = ("wearable")
        self.integrity = 12
        self.wear_effects = (5, 10, ("thorax", "abdomen", "left_arm", "right_arm"))    #one armour means 99% damage. Max armour is 100 which blocks all damage, however armour is not invincible.
        self.effects = []
        self.description = "A warm jacket"
        
      case "Apple":
        self.properties = ("edible")
        self.eat_effects = (9, 1, ())   #hunger, thirst, status effects  ((status effect name, duration), chance (out of 1)) (("food poisoning", 5), 0.2)
        self.integrity = 5 #(takes 5 days to go off, it will turn into a rotten apple)
        self.description = "an apple"
      case "Rotten apple":
        self.properties = ("edible")
        self.eat_effects = (4, 0, ((("food poisoning", 10),0.2)))
        self.integrity = 20 #maybe after 20 days turns into rotten stuff idk
        self.description = "a dry shrivelled up apple"


#======================

    
class Landmark:
  def __init__(self, type):
    self.type = type

def turnprint():
  global action_result_text
  cls()

  locations[player.location].write_description()
  print("\n---------------------------------")
  weather.write_description()
  print("\n---------------------------------")
  player.write_description()
  print("\n---------------------------------")
  print(action_result_text)

def prompt_action():
  action = input("What do you do? ")
  return action

def resolve_action(action):
  match action:
    case "north":
      time = locations[player.location].direction["north"][1]
      player.location = locations[player.location].direction["north"][0]
      ret = f"You travel north to {locations[player.location].distant_description}"
      
    case "south":
      time = locations[player.location].direction["south"][1]
      player.location = locations[player.location].direction["south"][0]
      ret = f"you travel south to {locations[player.location].distant_description}"
      
    case "wait":
      ret = f"you wait"
      time = 1
    case _:
      raise Exception()
  return (ret, time)

action_result_text = "You haven't done anything"
def turn():
  global action_result_text
  turnprint()
  action = prompt_action()
  try:
    action_results = resolve_action(action)
  except:
    turn()
  action_result_text, time = action_results[0], action_results[1]
  player.update_stats(time)
  weather.update(time)
  
  

  #print player info and describe location and surroundings, landmarks and any animals, weather, environment, time of day, etc.
  #prompt the player for their action
  #parse the action. The effect on the player, inventory, structures and environment. And the amount of time it takes, and how noisy it is. Animals nearby can be startled and attack or run away.
  #resolve the action and print the result of the action like "you eat the cheese and suddenly keel over, clutching your stomach, you don't feel very well (+5 food poisoning)"
  #Check to see if an animal encounter occurs, note that some actions like searching for animals explicitly cause this.

continue_temporary = input("Welcome to Zompocalypse, the educational zombie apocalypse survival game! Type \"y\" to play, anything else will quit the game (oh no) :( : ")
if (not continue_temporary.lower() == "y") or (__name__ != "__main__"):
  quit()
#===========otherwise start the game!!!!!!!!!!!!
cls()
player = Player()
weather = Weather()
locations = {  #directions from locations can be North/West/South/East OR In/Out for different buildings.
  "Southern grasslands":Location("Southern grasslands"),
  "Northern grasslands":Location("Northern grasslands"),
  "Spooky woods":Location("Spooky woods"),
  "Eastern forest":Location("Northern forest"),
  "Western woods":Location("Southern woods"),
  "Northern bushlands":Location("Western bushlands"),
  "Lake bank":Location("Lake bank"),
  "Island":Location("Island"),
  "Town":Location("Town"),
  "Mountain edge":Location("Mountain edge"),
  "Snowy peaks":Location("Snowy peaks"),
  "Abandoned hut":Location("Abandoned hut"),
  "Witch's hut":Location("Witch's hut"),
  "Townhouse 1":Location("Townhouse 1"),
  "Townhouse 2":Location("Townhouse 2"),
  "Clinic":Location("Clinic"),
  "Supermarket":Location("Supermarket"),
  "Church":Location("Church"),
  "Cheese shop":Location("Cheese shop"),
  "Mountain cave":Location("Mountain cave"),
  "Underground bunker":Location("Underground bunker"), #mechanic where looking around can reveal entrances possibly?
  "Ocean":Location("Ocean")
}


running = True
intro = "You wake up, you don't know how you got here, but you feel totally fine. You can't remember anything, not even your own name. The world is ending and the undead roam."

print(intro, "\n *****")
turnprint()

while running:
  turn()
  #time.sleep(0.1)
