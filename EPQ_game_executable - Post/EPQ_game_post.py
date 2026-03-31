import pygame
import random

pygame.init()

scoreboard = open("scoreboard_EPQ_game.txt","r") # opens scoreboard file to read

scores_list = [] # creates empty list of scores

for i in range(5): # reads each line of the file, copying the scoreboard to the list

    score_check = scoreboard.readline()

    score_check_val = score_check.split(",")
        
    score_check_val = int(score_check_val[0])

    scores_list.append(score_check_val)

scoreboard.close()

# xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   DISPLAY, TEXT, SOUND & IMAGES   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  

windowsize = pygame.display.get_desktop_sizes() # like a list containing one tuple of two integers

screen_ratio = 1536/864 # ratio of my laptops dimensions to keep display constant on all devices

windowsize_x = (windowsize[0])[0] # width of display
windowsize_y = (windowsize[0])[1] # height of display

if (windowsize_x/windowsize_y) > screen_ratio: # narrows display to match ratio if the screen is too wide

    windowsize_x = windowsize_y * screen_ratio

elif (windowsize_x/windowsize_y) < screen_ratio: # shortens display to match ratio if the screen is too tall

    windowsize_y = (screen_ratio / windowsize_x)**(-1)

screen = pygame.display.set_mode((windowsize_x, windowsize_y)) # sets display dimensions

pygame.display.set_caption('EPQ GAME')
pygame.display.set_icon(pygame.image.load('explosion_img_EPQ_game.png'))

quit_button = pygame.Rect(windowsize_x *0.05, windowsize_y * 0.85, windowsize_x *0.1, windowsize_y * 0.06) # pos,pos,dim,dim for quit button box

quit_colour = (255,255,255) # colour of quit box (variable so it can be changed once clicked)

stage_colour = (255,255,255)

font_slb = pygame.font.Font('SuperLegendBoy-4w8Y.ttf',round(24*(windowsize_x / 1536))) # font size scaled using 24 on my laptop width as reference
font_slb_half = pygame.font.Font('SuperLegendBoy-4w8Y.ttf',round(12*(windowsize_x / 1536))) # font size scaled using 12 on my laptop width as reference

background = pygame.transform.scale(pygame.image.load("ocean_background_EPQ_game.jpg"),(windowsize_x * 0.6,windowsize_y))
player_image = pygame.transform.scale(pygame.image.load("player_plane_EPQ_game.png"),(windowsize_x * 0.055,windowsize_y * 0.035))
enemy_plane_image = pygame.transform.scale(pygame.image.load("enemy_plane_EPQ_game.png"),(windowsize_x * 0.06, windowsize_y * 0.06))
enemy_missile_image = pygame.transform.scale(pygame.image.load("missile_EPQ_game.png"),(windowsize_x * 0.006, windowsize_y * 0.05))
enemy_plane_underside = pygame.transform.scale(pygame.image.load("enemy_plane_underside_EPQ_game.png"),(windowsize_x * 0.06, windowsize_y * 0.06))
explosion = pygame.transform.scale(pygame.image.load("explosion_img_EPQ_game.png"),(windowsize_x * 0.06, windowsize_y * 0.06))

click_sfx = pygame.mixer.Sound("click_EPQ_game.mp3")
explosion_sfx = pygame.mixer.Sound("Explosion_EPQ_game.mp3")
fwoosh_sfx = pygame.mixer.Sound("fwoosh_EPQ_game.mp3")
engine_sfx = pygame.mixer.Sound("engine_noise_EPQ_game.mp3")
engine_sfx.set_volume(0.1)

pygame.mixer.set_num_channels(32) # sets a higher number of channels to prevent sounds not being able to play

# xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   MOVEMENT, TIME, DATA, & SCORE   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

clock = pygame.time.Clock()
fps = 60 # frame rate

timer = 0 # rounded time
timer_raw = 0 # unrounded time

score = 0 # rounded score
score_raw = 0 # unrounded score

stage_rand_dif = 30 # affects enemy spawn rate (lower values = higher rate)
stage = 1
add_dif = True

player_x = windowsize_x * 0.465 # player's starting position
player_y = windowsize_y * 0.55

# xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   GAME LOOP BOOLEANS   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx 

playing = True
gamestart = False
player_hit = False
pause = False

# xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   CLASSES & GROUPS   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

class Player(pygame.sprite.Sprite): # PLAYER CLASS
    
    def __init__(self, x, y):
        super().__init__()
        
        self.image = player_image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x,y)
        self.speed = windowsize_x * 0.3
        
    def update(self):
        
        self.move()
        player_hit = self.check_collisions()
        return player_hit

    def move(self):

        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) or (keys[pygame.K_RIGHT] or keys[pygame.K_d]):

            pass

        else:

            self.image = player_image # resets rotation due to horizontal movement

        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and (keys[pygame.K_RIGHT] or keys[pygame.K_d]): # doesn't move horizontally if inputs are overlapped
                                                     
            self.image = player_image # resets rotation due to horizontal movement
            
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:

            self.image = pygame.transform.rotate(player_image, 5) # rotates anticlockwise when moving left

            if (keys[pygame.K_UP] or keys[pygame.K_w]) or (keys[pygame.K_DOWN] or keys[pygame.K_s]):

                self.rect.x -= self.speed * dt * 0.5 # lowers horizontal speed if moving vertically also

            else:
                                                           
                self.rect.x -= self.speed * dt # moves relative to fps

            if self.rect.x < windowsize_x * 0.2: # when player at left edge of screen

                self.image = player_image # resets rotation due to horizontal movement 

                self.rect.x = windowsize_x * 0.2 # stops at left edge of screen
              
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:

            self.image = pygame.transform.rotate(player_image, -5) # rotates anticlockwise when moving left

            if (keys[pygame.K_UP] or keys[pygame.K_w]) or (keys[pygame.K_DOWN] or keys[pygame.K_s]):

                self.rect.x += self.speed * dt * 0.5 # lowers horizontal speed if moving vertically also

            else:
                                                  
                self.rect.x += self.speed * dt # moves relative to fps

            if self.rect.x > windowsize_x * 0.73: # when player at right edge of screen

                self.image = player_image # resets rotation due to horizontal movement 

                self.rect.x = windowsize_x * 0.73 # stops at right edge of screen

        if (keys[pygame.K_UP] or keys[pygame.K_w]) and (keys[pygame.K_DOWN] or keys[pygame.K_s]):

            pass # doesn't move vertically if inputs are overlapped

        elif keys[pygame.K_UP] or keys[pygame.K_w]:
                                                  
            self.rect.y -= self.speed * dt * 0.5 # moves relative to fps

            if self.rect.y < windowsize_y * 0.4: # when player at max alt

                self.rect.y = windowsize_y * 0.4 # stops there

        elif keys[pygame.K_DOWN] or keys[pygame.K_s]: 
                                                  
            self.rect.y += self.speed * dt * 0.5 # moves relative to fps

            if self.rect.y > windowsize_y * 0.69: # when player at min alt

                self.rect.y = windowsize_y * 0.69 # stops there

        #if keys[pygame.K_e]:

            #player_hit = True
            #return player_hit

    def check_collisions(self):

        if pygame.sprite.spritecollide(self, enemyMissile_group, False):

            player_hit = True
            explosion_sfx.play()
            return player_hit

        else:
            
            player_hit = False
            return player_hit

class EnemyPlane(pygame.sprite.Sprite): # ENEMY AIR CLASS \/
    
    def __init__(self, x, y):
        super().__init__()
        
        self.image = enemy_plane_image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x,y) 
        self.speed = windowsize_x * 0.15
        self.down = False
        self.fired = False

    def update(self):

        self.move()
        self.check_collisions()

    def move(self):

        if self.rect.y <= windowsize_y * 0.2 and self.down == False:

            self.rect.y += self.speed * dt # moves down if hasn't yet reached firing point

        else:

            self.image = enemy_plane_underside # underside when moving up

            self.rect.y -= self.speed * dt * 0.8 # moves up

            self.down = True

            if self.rect.y < windowsize_y * -0.1:

                enemyPlane_group.remove(self) # removes sprite once it has exited the screen

        if self.down == True and self.fired == False:

            rand_missile_pos = random.randint(0,1) # shoots missile randomly from either left or right wing

            enemy_missile = EnemyMissile(self.rect.x + (windowsize_x * (0.01 + (rand_missile_pos * 0.04))), self.rect.y + (windowsize_y * 0.03)) 
            enemyMissile_group.add(enemy_missile)

            fwoosh_sfx.play()

            self.fired = True

    def check_collisions(self):

        pass

class EnemyMissile(pygame.sprite.Sprite): # ENEMY MISSILE CLASS \/
    
    def __init__(self, x, y):
        super().__init__()

        self.image = enemy_missile_image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x,y) 
        self.speed = windowsize_y * 0.5

    def update(self):

        self.move()
        self.check_collisions()

    def move(self):

        self.rect.y += self.speed * dt # goes down

        if self.rect.y > windowsize_y * 1.1:

            enemyMissile_group.remove(self) # removes sprite once it has exited the screen

    def check_collisions(self):

        if pygame.sprite.spritecollide(self, player_group, False) and player_hit == True:

            self.image = explosion # explodes if game over

player_group = pygame.sprite.Group() # defines sprite groups

enemyPlane_group = pygame.sprite.Group()

enemyMissile_group = pygame.sprite.Group()

player = Player(player_x,player_y) # creates instance of Player class
player_group.add(player) # adds instance of class to group

# xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   GAME LOOP   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx 

while playing: # game loop

    dt = clock.tick(fps) / 1000 # calcualtes delta time (dt) in seconds (ms/1000)

    keys = pygame.key.get_pressed() # gets pressed keys on keyboard

    ##################

    for event in pygame.event.get(): # gets event inputs

        if event.type == pygame.QUIT: # x out of window

            playing = False

        elif event.type == pygame.MOUSEBUTTONDOWN: # mouse clicked

            if quit_button.collidepoint(event.pos):
                
                quit_colour = (255,0,0)
                click_sfx.play()
                playing = False # exits out of game loop if quit button pressed

        elif keys[pygame.K_p] and pause == False and gamestart == True:
                
            click_sfx.play()
            engine_sfx.stop() 
            gamestart = False
            pause = True

        elif keys[pygame.K_p] and pause == True:
                
            click_sfx.play()
            gamestart = True
            pause = False

    ################## \/ IN ORDER OF LAYERING \/ ##################

    screen.fill((0,0,0)) # fills the screen in black to allow text blitted outside the background to be updated

    screen.blit(font_slb.render("SCORE : " + str(score),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.1))
    screen.blit(font_slb.render("TIME : " + str(timer),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.2))
    screen.blit(font_slb.render("STAGE : " + str(stage),True,stage_colour),(windowsize_x * 0.82,windowsize_y * 0.3))
    screen.blit(font_slb.render("------------",True,(100,100,100)),(windowsize_x * 0.81,windowsize_y * 0.35))
    screen.blit(font_slb.render("-SCOREBOARD-",True,(255,255,255)),(windowsize_x * 0.81,windowsize_y * 0.4))
    screen.blit(font_slb.render("1. " + str(scores_list[0]),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.48))
    screen.blit(font_slb.render("2. " + str(scores_list[1]),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.58))
    screen.blit(font_slb.render("3. " + str(scores_list[2]),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.68))
    screen.blit(font_slb.render("4. " + str(scores_list[3]),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.78))
    screen.blit(font_slb.render("5. " + str(scores_list[4]),True,(255,255,255)),(windowsize_x * 0.82,windowsize_y * 0.88))

    pygame.draw.rect(screen,quit_colour,quit_button,2)
    screen.blit(font_slb.render("QUIT",True,quit_colour),(windowsize_x * 0.07,windowsize_y * 0.865))

    screen.blit(font_slb.render("CONTROLS :",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.1))
    screen.blit(font_slb_half.render("LEFT ARROW = MOVE LEFT",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.15))
    screen.blit(font_slb_half.render("RIGHT ARROW = MOVE RIGHT",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.175))
    screen.blit(font_slb_half.render("UP ARROW = MOVE UP",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.2))
    screen.blit(font_slb_half.render("DOWN ARROW = MOVE DOWN",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.225))
    screen.blit(font_slb_half.render("P = PAUSE",True,(0,255,0)),(windowsize_x * 0.02,windowsize_y * 0.25))
                                        
    screen.blit(background,(windowsize_x * 0.2,0)) # displays background on the screen

    if pause == True:

        screen.blit(font_slb.render("PAUSED",True,(0,255,0)),(windowsize_x * 0.45,windowsize_y * 0.2))

    pygame.draw.line(screen,(0,255,0), (windowsize_x * 0.2, windowsize_y * 0.4), (windowsize_x * 0.8, windowsize_y * 0.4), 2)
    pygame.draw.line(screen,(0,255,0), (windowsize_x * 0.2, windowsize_y * 0.72), (windowsize_x * 0.8, windowsize_y * 0.72), 2)
    screen.blit(font_slb_half.render("MAX ALT",True,(0,255,0)),(windowsize_x * 0.14,windowsize_y * 0.4))
    screen.blit(font_slb_half.render("MIN ALT",True,(0,255,0)),(windowsize_x * 0.14,windowsize_y * 0.72))
    
    player_group.draw(screen) # draws player onto screen (group of one sprite of Player class)

    enemyPlane_group.draw(screen) # draws enemy planes onto screen

    enemyMissile_group.draw(screen) # draws missiles onto screen

    keys = pygame.key.get_pressed() # gets pressed keys on keyboard

    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   GAMESTART   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx 

    if gamestart == True: # PLAYING

        if engine_sfx.get_num_channels() < 1:

            engine_sfx.play(-1) # loops audio in one channel

        timer_raw += dt # updates timer from 0 when game started
        timer = round(timer_raw,1) # to 1 d.p.
       
        score_raw += 8 * dt # adds approximately 8 score over every second
        score = round(score_raw) # whole number score

        player_hit = player.update() # True or False from check collisions, also updates

        enemyPlane_group.update()

        enemyMissile_group.update()

        if score > 16:

            randvar = random.randint(1,stage_rand_dif)

            if randvar == 1:

                rand_eplane_pos = random.randint(0,6) # chooses one of 7 columns to add plane to

                enemy_plane = EnemyPlane(windowsize_x * (0.23 + (rand_eplane_pos * 0.08)),windowsize_y * -0.2)
                enemyPlane_group.add(enemy_plane) # spawns enemy at random column position

            if stage < 5:

                stage_colour = (255,255,255)

            elif stage >= 5:

                stage_colour = (255,150,150)

                if stage >= 7:

                    stage_colour = (255,80,80)

                    if stage >= 10:

                        stage_colour = (255,0,0)

            if score % 250 == 0 and add_dif == True:

                if stage != 10:
                    
                    stage_rand_dif -= round(10/stage)
                    
                stage += 1
                            
                add_dif = False

            if score % 250 != 0:

                add_dif = True

    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   INITAL START   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  

    elif player_hit == False and pause == False:

        screen.blit(font_slb.render("PRESS ENTER TO START",True,(0,255,0)),(windowsize_x * 0.36,windowsize_y * 0.25))
        
        if keys[pygame.K_RETURN]:
            
            gamestart = True # allows 'if gamestart == True' to run once enter is pressed, starting game

    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   GAME OVER   xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

    if player_hit == True: 

        gamestart = False # stops movement etc once player is hit

        screen.blit(font_slb.render("GAME OVER",True,(255,0,0)),(windowsize_x * 0.44,windowsize_y * 0.2)) 
        screen.blit(font_slb.render("PRESS ENTER TO RESTART",True,(255,0,0)),(windowsize_x * 0.35,windowsize_y * 0.25))

        if keys[pygame.K_RETURN]:
            
            if scores_list[4] < score:

                scores_list[4] = score

                for i in range(4):

                    if scores_list[3-i] < scores_list[4-i]:

                        placehold = scores_list[3-i]
                        scores_list[3-i] = scores_list[4-i]
                        scores_list[4-i] = placehold
                        
            pygame.sprite.Group.empty(enemyPlane_group) # removes all sprites from the groups
            pygame.sprite.Group.empty(enemyMissile_group)

            player.rect.x = player_x # puts player back in center
            player.rect.y = player_y

            timer, timer_raw, score, score_raw, stage, stage_rand_dif = 0, 0, 0, 0, 1, 30 # resets timer, score, and stage
            
            gamestart,player_hit = True,False # allows movement and resets player_hit to false once enter is pressed
        
    pygame.display.flip() # updates display with new outputs

scoreboard = open("scoreboard_EPQ_game.txt","w")

for i in range(5):

    scoreboard.write(str(scores_list[i]) + "," + "\n") # writes scores list to scoreboard file, saving them

scoreboard.close()
pygame.quit()
