import pygame
import math
import random
import asyncio
import sys

# --- Setup ---
WIDTH, HEIGHT = 900, 700
pygame.init()

try:
    pygame.mixer.init()
except:
    pass

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

WHITE, BLACK = (255,255,255),(0,0,0)
GREY = (40,40,40)
RED, GREEN, CYAN, BLUE, YELLOW = (255,50,50),(50,255,50),(50,255,255),(50,50,255),(255,255,0)

font = pygame.font.SysFont("Arial",22,True)
big_font = pygame.font.SysFont("Arial",55,True)

# --- Game State ---
state="loading"
engine_on=False
speed=0
rpm=0
fuel=100
gear=1
car_x=450
road_y=0
traffic=[]
score=0
high_score=0
difficulty=1

# --- Loading Timer ---
load_timer=120

# --- Traffic ---
def spawn_traffic():
    if len(traffic)<3+difficulty:
        lanes=[320,450,580]
        traffic.append({
            'x':random.choice(lanes),
            'y':random.randint(-600,-100),
            'speed':random.uniform(2+difficulty,4+difficulty)
        })

# --- Reset ---
def reset():
    global speed,rpm,fuel,gear,car_x,traffic,score,engine_on
    speed=0; rpm=0; fuel=100; gear=1; car_x=450
    traffic.clear(); score=0; engine_on=False

# --- Draw Dial ---
def dial(x,y,r,val,maxv,label,color):
    pygame.draw.arc(screen,(60,60,60),(x-r,y-r,r*2,r*2),0,math.pi,10)
    ang=math.pi-(val/maxv)*math.pi
    ex=x+(r-10)*math.cos(ang)
    ey=y-(r-10)*math.sin(ang)
    pygame.draw.line(screen,color,(x,y),(ex,ey),4)
    txt=font.render(f"{label}:{int(val)}",True,WHITE)
    screen.blit(txt,(x-50,y+15))

# --- MAIN LOOP ---
async def main():
    global state,engine_on,speed,rpm,fuel,gear,car_x,road_y
    global traffic,score,high_score,load_timer,difficulty

    running=True
    while running:
        screen.fill((15,15,15))
        keys=pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running=False

            if event.type==pygame.KEYDOWN:

                if state=="menu":
                    if event.key==pygame.K_1: difficulty=1; state="play"
                    if event.key==pygame.K_2: difficulty=2; state="play"
                    if event.key==pygame.K_3: difficulty=3; state="play"

                elif state=="gameover":
                    if event.key==pygame.K_RETURN:
                        reset()
                        state="menu"

                elif state=="play":
                    if event.key in [pygame.K_LALT,pygame.K_RALT]:
                        engine_on=not engine_on

                    if event.key==pygame.K_r and speed<5:
                        fuel=100

        # --- LOADING ---
        if state=="loading":
            txt=big_font.render("LOADING...",True,WHITE)
            screen.blit(txt,(WIDTH//2-150,300))
            load_timer-=1
            if load_timer<=0:
                state="menu"

        # --- MENU ---
        elif state=="menu":
            screen.blit(big_font.render("CAR SIM PRO",True,CYAN),(WIDTH//2-200,150))
            screen.blit(font.render("Select Difficulty:",True,WHITE),(WIDTH//2-100,250))
            screen.blit(font.render("1 - Easy  2 - Medium  3 - Hard",True,WHITE),(WIDTH//2-160,300))

        # --- GAMEOVER ---
        elif state=="gameover":
            screen.blit(big_font.render("GAME OVER",True,RED),(WIDTH//2-170,200))
            screen.blit(font.render(f"Score: {int(score)}",True,WHITE),(WIDTH//2-60,300))
            screen.blit(font.render(f"High Score: {int(high_score)}",True,CYAN),(WIDTH//2-90,350))
            screen.blit(font.render("Press ENTER",True,WHITE),(WIDTH//2-80,400))

        # --- GAME ---
        elif state=="play":

            # Gear
            if speed<30: gear=1
            elif speed<60: gear=2
            elif speed<100: gear=3
            elif speed<150: gear=4
            else: gear=5

            # Physics
            if engine_on and fuel>0:
                if keys[pygame.K_w]:
                    rpm=min(8000,rpm+40)
                    speed=min(240,speed+0.6)
                    fuel-=0.02
                else:
                    rpm=max(800,rpm-25)
                    speed*=0.99
            else:
                rpm*=0.9
                speed*=0.985

            if keys[pygame.K_s]: speed*=0.94
            if keys[pygame.K_a]: car_x-=6
            if keys[pygame.K_d]: car_x+=6
            car_x=max(280,min(620,car_x))

            # Traffic
            spawn_traffic()
            for t in traffic[:]:
                t['y']+=(speed/10)+t['speed']
                if t['y']>HEIGHT:
                    traffic.remove(t)
                    score+=10

                if abs(car_x-t['x'])<40 and abs(580-t['y'])<80:
                    if score>high_score:
                        high_score=score
                    state="gameover"

            # Road
            pygame.draw.rect(screen,GREY,(250,0,400,HEIGHT))
            road_y+=speed/10
            if road_y>80: road_y=0
            for i in range(-80,HEIGHT,80):
                pygame.draw.rect(screen,WHITE,(445,i+road_y,10,40))

            # Traffic
            for t in traffic:
                pygame.draw.rect(screen,YELLOW,(t['x']-20,t['y'],40,80))

            # Player Car
            pygame.draw.rect(screen,BLUE,(car_x-20,580,40,80))
            pygame.draw.circle(screen,BLACK,(car_x-10,650),6)
            pygame.draw.circle(screen,BLACK,(car_x+10,650),6)

            # Dashboard
            pygame.draw.rect(screen,BLACK,(0,0,WIDTH,180))
            dial(180,100,70,speed,240,"SPD",CYAN)
            dial(720,100,70,rpm,8000,"RPM",GREEN if rpm<7000 else RED)

            screen.blit(big_font.render(f"G{gear}",True,WHITE),(420,40))

            # Fuel
            pygame.draw.rect(screen,(60,60,60),(350,140,200,15))
            pygame.draw.rect(screen,GREEN if fuel>20 else RED,(350,140,fuel*2,15))

            # Score
            screen.blit(font.render(f"Score: {int(score)}",True,WHITE),(20,200))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()
    sys.exit()

asyncio.run(main())