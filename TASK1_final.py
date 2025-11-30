#please zoom out to see the full code and comments
import pygame
import random
import sys 

pygame.init()
running = True
screen = pygame.display.set_mode((1024,768),0,0)
clock = pygame.time.Clock()
FPS = 60
white = (255,255,255)
black = (0,0,0)
green= (4,255,0)
yellow = (255,238,0)
grid = [[(0) for x in range(96)] for x in range(128)]    #will be utilised by class cell  
grid1 = [[(0) for x in range(96)] for x in range(128)]   #will be utilised by class cell_parameters
grid_time = 0.0

class cell:                                     #objects of this class, i.e grid will just be drawn on the screen
    def __init__(self,xpos,ypos,color):
        self.color = color
        self.xpos = xpos
        self.ypos = ypos
        self.rect = pygame.Rect(xpos,ypos,8,8)

class cell_parameters:                          #objects of this class, corresponding to each cell on the grid, will actually hold info about the three following parameters and these will be changed by ants
    def __init__(self,pheromone,pheromone_influence,color):
        self.pheromone = pheromone
        self.pheromone_influence = pheromone_influence
        self.color = color                      #0 for white, 1 for black

class ant:
    def __init__(self,x,y,direction,color,ant_pheromone,time,steps=0):
        self.x = x
        self.y = y
        self.direction = direction
        self.color = color
        self.steps = steps
        self.time = time
        self.ant_pheromone = ant_pheromone     #will be 1 for ant1, 2 for ant2, 0 by default
    
    def step_forward(self):
        self.steps += 1
        if self.direction == 0: #0=up
            if self.y<=0:       #checking for out of screen 
                self.y = 95
            else:
                self.y -= 1
        if self.direction == 1: #1=right
            if self.x>=127:     #checking for out of screen
                self.x = 0
            else:
                self.x += 1
        if self.direction == 2: #2=down
            if self.y>=95:      #checking for out of screen
                self.y = 0
            else:
                self.y += 1
        if self.direction == 3: #3=right
            if self.x<=0:       #checking for out of screen
                self.x = 127
            else:
                self.x -= 1
        pygame.draw.rect(background, self.color, grid[self.x][self.y].rect)  #each ant will draw itself as a green/yellow square while moving

    #maximum pheromone influence on any cell will be 80, i.e. chances of ignoring turning rule with self pheromone will be 0.8 if it is 80.
    #in case of self pheromone, we subtract the pheromone influence from 100 because if probability of ignoring turning rule is 0.8, following rule would be 0.2
    #we use random.randint(1,100) to generate int from 1 to 100 and  it will be less than the given influence/100-influence, with probability = influence/100-influence
    
    def move(self):
        self.time += clock.tick(FPS)/1000  #each ant will have its own time counter
        if self.time>=0.01:

            if grid1[self.x][self.y].pheromone == self.ant_pheromone and random.randint(1,100)<=(100-grid1[self.x][self.y].pheromone_influence):    #self pheromone probability rule
                self.direction = (self.direction + 1 - (2*grid1[self.x][self.y].color)) % 4 #with p=0.2.
                # grid1[self.x][self.y].color = 1 if black, 0 if white
                #if its a black square, we get direction+1-(2*1) which is (direction -1)%4 -->anticlockwise. in case of white square, direction +1 -(2*0) which is (direction + 1)%4 -->clockwise
            
            elif grid1[self.x][self.y].pheromone == (3-self.ant_pheromone) and random.randint(1,100)<=grid1[self.x][self.y].pheromone_influence:   #3-self.ant_pheromone will give cross pheromone because ant1 pheromone is 1 and ant2 pheromone is 2.
                self.direction = (self.direction + 1 - (2*grid1[self.x][self.y].color)) % 4 #with p=0.8
            
            else:
                self.direction = (self.direction + 1- (2*grid1[self.x][self.y].color)) % 4  #with p=1
            
            grid1[self.x][self.y].pheromone = self.ant_pheromone                #ant sets its own pheromone on the square
            grid1[self.x][self.y].pheromone_influence = 80                      #with fresh influence  =80
            grid1[self.x][self.y].color = 1 - grid1[self.x][self.y].color       # white(0) is changed to black(1) and vice versa
            
            grid_time = 0.0                                                     #resets grid time to indicate a step has been taken
            self.time = 0.0                                                     #ant resets its own time for taking next step
            self.step_forward()                                                 #finally takes a step forward to next square
    
ant1 = ant(random.randint(0, 128),random.randint(0, 96),random.randint(0,3),yellow,1,0.0)   #initialising both ants with random initial position and random initial direction
ant2 = ant(random.randint(0, 128),random.randint(0, 96),random.randint(0,3),green,2,0.0)

for i in range(128):
        for j in range(96):
            grid1[i][j] = cell_parameters(0,0,0)  #initially setting all cell's pheromone to , i.e. null and the influence to 0, and the color to 0 by default

while running:
    background = pygame.Surface((screen.get_size()))
    background.fill(white)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            running = False
            sys.exit()  

    #following variable is the grid time, which will be changed to 0 by the ants after moving each step
    grid_time += clock.tick(FPS)/1000

    for i in range(128):
        for j in range(96):

            if grid1[i][j].color == 0:  #if cell is white, draw a white cell by utilising class cell
                grid[i][j] = cell(8*i,8*j,white)
                pygame.draw.rect(background, white, grid[i][j].rect)
            
            elif grid1[i][j].color == 1: #if cell is black, draw a black cell by utilising class cell
                grid[i][j] = cell(8*i,8*j,black)
                pygame.draw.rect(background, black, grid[i][j].rect)

            if grid_time>=0.01 and grid1[i][j].pheromone_influence>0: #pheromone decay mechanism
                grid1[i][j].pheromone_influence -= 16  #in five steps, 80 becomes 0

    i=128  #drawing vertical lines
    while i!=0:
        pygame.draw.line(background, (50,50,50), (i*8,0), (i*8,768))
        i=i-1
 
    i=96   #drawing horizontal lines
    while i!=0:
        pygame.draw.line(background, (50,50,50), (0,i*8), (1024,i*8))
        i=i-1



    ant2.move()
    ant1.move()
    
    screen.blit(background, (0,0))
    pygame.display.update()
    