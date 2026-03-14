import pygame
import math
import heapq
import random
import time

try:
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass

pygame.init()
pygame.font.init()

sw, sh = 1250, 800
gw, gh = 800, 800   
pw = sw - gw        
win = pygame.display.set_mode((sw, sh))
pygame.display.set_caption("Pro Pathfinding Agent")

try:
    font = pygame.font.SysFont("segoeuisemibold", 15)
    title_font = pygame.font.SysFont("segoeuisemibold", 22)
    bold_font = pygame.font.SysFont("segoeui", 15, bold=True)
except:
    font = pygame.font.SysFont("arial", 14, bold=True)
    title_font = pygame.font.SysFont("arial", 20, bold=True)
    bold_font = font

bg_col = (13, 14, 21)            
panel_bg = (20, 22, 32)          
card_bg = (28, 31, 45)           
grid_bg = (22, 24, 35)           
grid_outline = (35, 38, 55)      
wall_base = (150, 25, 30)        
wall_top = (235, 60, 70)         
path_col = (0, 229, 255)         
vis_col = (25, 45, 70)           
front_col = (45, 90, 130)        
start_col = (0, 255, 136)        
goal_col = (255, 0, 127)         
text_col = (245, 250, 255)       
text_muted = (140, 155, 175)     

rows, cols = 20, 20
density = 0.0
algo = "A-Star"
heur = "Manhattan"
dyn = False
state = "Idle" 
draw_mode = "Wall"

grid = []
path = []
vis = []
front = []
path_idx = 0
start = (0, 0)
goal = (19, 19)

ax, ay = 0.0, 0.0
agent_angle = 0.0  
speed = 0.12

q = []
came_from = {}
g_score = {}
count = 0
t1 = 0

nodes_vis = 0
path_cost = 0
exec_time = 0.0
status = "Ready"

def reset_map():
    global grid, path, vis, front, state, status, start, goal, ax, ay, agent_angle
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if random.random() < density:
                grid[r][c] = 1
    start = (0, 0)
    goal = (cols-1, rows-1)
    grid[start[1]][start[0]] = 0
    grid[goal[1]][goal[0]] = 0
    path, vis, front = [], [], []
    state = "Idle"
    ax, ay = start[0], start[1]
    agent_angle = 0.0
    status = "Map Created"

reset_map()

def get_dist(p1, p2, h_type):
    x1, y1 = p1
    x2, y2 = p2
    if h_type == "Manhattan":
        return abs(x1 - x2) + abs(y1 - y2)
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def init_search(curr_start):
    global q, came_from, g_score, vis, front, path, count, t1, state, status
    q = []
    count = 0
    heapq.heappush(q, (0, count, curr_start))
    came_from = {}
    g_score = {curr_start: 0}
    vis = []
    front = [curr_start]
    path = []
    state = "Searching"
    status = "Calculating..."
    t1 = time.time()

def search_step():
    global state, status, path, exec_time, nodes_vis, path_cost, count, path_idx
    if not q:
        state = "Idle"
        status = "No Path Exists"
        return

    curr = heapq.heappop(q)[2]
    if curr in front: front.remove(curr)
    vis.append(curr)
    nodes_vis = len(vis)

    if curr == goal:
        p = []
        while curr in came_from:
            p.append(curr)
            curr = came_from[curr]
        p.reverse()
        path = p
        state = "Moving"
        status = "Engaging Target"
        exec_time = (time.time() - t1) * 1000
        path_cost = len(path)
        path_idx = 0
        return

    x, y = curr
    nbrs = [(x+1,y), (x-1,y), (x,y+1), (x,y-1)]
    for nx, ny in nbrs:
        if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] != 1:
            temp_g = g_score.get(curr, 0) + 1
            if (nx, ny) not in g_score or temp_g < g_score[(nx, ny)]:
                came_from[(nx, ny)] = curr
                g_score[(nx, ny)] = temp_g
                h_val = get_dist((nx, ny), goal, heur)
                score = temp_g + h_val if algo == "A-Star" else h_val
                count += 1
                heapq.heappush(q, (score, count, (nx, ny)))
                if (nx, ny) not in front and (nx, ny) not in vis:
                    front.append((nx, ny))

def draw_btn(x, y, w, h, text, mx, my, active=False, is_primary=False):
    hover = x < mx < x+w and y < my < y+h
    
    if active:
        col = (38, 166, 154) if not hover else (50, 180, 170)
        border_col = (100, 220, 200)
    elif is_primary:
        col = (0, 120, 215) if not hover else (20, 140, 235)
        border_col = (80, 180, 255)
    else:
        col = (40, 44, 55) if not hover else (55, 60, 75)
        border_col = (65, 70, 85)

    pygame.draw.rect(win, (10, 10, 15), (x, y+3, w, h), border_radius=6)
    pygame.draw.rect(win, col, (x, y, w, h), border_radius=6)
    pygame.draw.rect(win, border_col, (x, y, w, h), width=1, border_radius=6)
    
    txt = bold_font.render(text, True, text_col if active or is_primary else (210, 220, 230))
    win.blit(txt, (x + w//2 - txt.get_width()//2, y + h//2 - txt.get_height()//2))
    return hover

def draw_3d_tile(surface, x, y, w, h, base_col, top_col, highlight=None):
    pygame.draw.rect(surface, base_col, (x, y, w, h), border_radius=4)
    pygame.draw.rect(surface, top_col, (x, y, w, h-5), border_radius=4)
    if highlight:
        pygame.draw.rect(surface, highlight, (x, y, w, h-5), width=2, border_radius=4)

def draw_cyber_agent(surface, cx, cy, size, angle):
    rob_surf = pygame.Surface((size*3, size*3), pygame.SRCALPHA)
    center = size * 1.5
    
    pts = [
        (center + size*1.2, center),               
        (center - size*0.8, center + size*0.9),    
        (center - size*0.4, center),               
        (center - size*0.8, center - size*0.9)     
    ]
    
    pygame.draw.polygon(rob_surf, (20, 25, 35), pts)
    pygame.draw.polygon(rob_surf, path_col, pts, width=2)
    
    cockpit = [
        (center + size*0.5, center),
        (center - size*0.1, center + size*0.2),
        (center - size*0.1, center - size*0.2)
    ]
    pygame.draw.polygon(rob_surf, (0, 255, 255), cockpit)
    
    pygame.draw.circle(rob_surf, (255, 50, 100), (center - size*0.6, center - size*0.3), size*0.15)
    pygame.draw.circle(rob_surf, (255, 50, 100), (center - size*0.6, center + size*0.3), size*0.15)
    
    rotated_rob = pygame.transform.rotate(rob_surf, -math.degrees(angle))
    rob_rect = rotated_rob.get_rect(center=(cx, cy))
    surface.blit(rotated_rob, rob_rect.topleft)

run = True
clock = pygame.time.Clock()

while run:
    clock.tick(60)
    mx, my = pygame.mouse.get_pos()
    clicked = False
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: clicked = True

    cw, ch = gw / cols, gh / rows

    if pygame.mouse.get_pressed()[0] and mx < gw and state == "Idle":
        c, r = int(mx // cw), int(my // ch)
        if 0 <= c < cols and 0 <= r < rows:
            if draw_mode == "Wall" and (c, r) != start and (c, r) != goal:
                grid[r][c] = 1
            elif draw_mode == "Start" and grid[r][c] != 1:
                start = (c, r)
                ax, ay = start
            elif draw_mode == "Goal" and grid[r][c] != 1:
                goal = (c, r)

    if pygame.mouse.get_pressed()[2] and mx < gw and state == "Idle":
        c, r = int(mx // cw), int(my // ch)
        if 0 <= c < cols and 0 <= r < rows and draw_mode == "Wall":
            grid[r][c] = 0

    if state == "Searching":
        steps_per_frame = 5 
        for _ in range(steps_per_frame):
            if state == "Searching":
                search_step()

    if state == "Moving" and path and path_idx < len(path):
        tx, ty = path[path_idx]
        target_angle = math.atan2(ty - ay, tx - ax)
        diff = (target_angle - agent_angle + math.pi) % (2 * math.pi) - math.pi
        agent_angle += diff * 0.2 
        dist = math.hypot(tx - ax, ty - ay)
        
        if dyn and random.random() < 0.01:
            rx, ry = random.randint(0, cols-1), random.randint(0, rows-1)
            if (rx, ry) != start and (rx, ry) != goal and (rx, ry) != (int(ax), int(ay)):
                grid[ry][rx] = 1
                if (rx, ry) in path[path_idx:]:
                    status = "Obstacle Detected! Replanning..."
                    curr_node = (int(ax + 0.5), int(ay + 0.5))
                    init_search(curr_node)

        if state == "Moving": 
            if dist < speed:
                ax, ay = tx, ty
                path_idx += 1
            else:
                ax += (tx - ax) / dist * speed
                ay += (ty - ay) / dist * speed
                
            if path_idx >= len(path):
                state = "Idle"
                status = "Mission Accomplished!"

    win.fill(bg_col)
    
    for r in range(rows):
        for c in range(cols):
            x, y = int(c * cw) + 1, int(r * ch) + 1
            w, h = int(cw) - 2, int(ch) - 2
            
            if grid[r][c] == 1:
                draw_3d_tile(win, x, y, w, h, wall_base, wall_top)
            else:
                color = grid_bg
                if (c, r) in vis: color = vis_col
                elif (c, r) in front: color = front_col
                pygame.draw.rect(win, color, (x, y, w, h), border_radius=3)
                pygame.draw.rect(win, grid_outline, (x, y, w, h), width=1, border_radius=3)

    sx, sy = int(start[0]*cw)+1, int(start[1]*ch)+1
    gx, gy = int(goal[0]*cw)+1, int(goal[1]*ch)+1
    draw_3d_tile(win, sx, sy, int(cw)-2, int(ch)-2, (0, 150, 80), start_col, highlight=(255, 255, 255))
    draw_3d_tile(win, gx, gy, int(cw)-2, int(ch)-2, (150, 0, 80), goal_col, highlight=(255, 255, 255))

    if path and state in ["Moving", "Idle"]:
        pts = [(int(c*cw + cw/2), int(r*ch + ch/2)) for c, r in [(int(ax+0.5), int(ay+0.5))] + path[path_idx:]]
        if len(pts) > 1:
            pygame.draw.lines(win, path_col, False, pts, max(3, int(cw/6)))
            for pt in pts:
                pygame.draw.circle(win, (255, 255, 255), pt, 4)

    px_cx, px_cy = int(ax*cw + cw/2), int(ay*ch + ch/2)
    draw_cyber_agent(win, px_cx, px_cy, cw*0.8, agent_angle)

    pygame.draw.rect(win, panel_bg, (gw, 0, pw, sh))
    pygame.draw.rect(win, (45, 50, 70), (gw, 0, 2, sh)) 
    
    pad = 25                    
    el_w = pw - (pad * 2)       
    px = gw + pad               
    
    win.blit(title_font.render("System Override", True, text_col), (px, pad))
    pygame.draw.line(win, (60, 65, 85), (px, pad + 30), (px + el_w, pad + 30), 2)
    
    pygame.draw.rect(win, card_bg, (px, pad + 45, el_w, 135), border_radius=8)
    win.blit(font.render("Environment Brush Mode", True, text_muted), (px + 15, pad + 55))
    
    btn_w = (el_w - 50) // 3
    if draw_btn(px + 15, pad + 80, btn_w, 35, "Wall", mx, my, draw_mode=="Wall") and clicked: draw_mode = "Wall"
    if draw_btn(px + 15 + btn_w + 10, pad + 80, btn_w, 35, "Start", mx, my, draw_mode=="Start") and clicked: draw_mode = "Start"
    if draw_btn(px + 15 + (btn_w + 10)*2, pad + 80, btn_w, 35, "Goal", mx, my, draw_mode=="Goal") and clicked: draw_mode = "Goal"

    win.blit(font.render(f"Obstacle Density: {density:.2f}", True, text_muted), (px + 15, pad + 135))
    if draw_btn(px + el_w - 95, pad + 128, 35, 35, "-", mx, my) and clicked and density > 0 and state == "Idle": density -= 0.05; reset_map()
    if draw_btn(px + el_w - 50, pad + 128, 35, 35, "+", mx, my) and clicked and density < 0.9 and state == "Idle": density += 0.05; reset_map()

    y_offset = pad + 195  
    if draw_btn(px, y_offset, el_w, 42, "Generate Random Grid", mx, my) and clicked and state == "Idle": reset_map()
    y_offset += 52
    if draw_btn(px, y_offset, el_w, 42, f"Algorithm: {algo}", mx, my) and clicked and state == "Idle": algo = "Greedy BFS" if algo == "A-Star" else "A-Star"
    y_offset += 52
    if draw_btn(px, y_offset, el_w, 42, f"Heuristic: {heur}", mx, my) and clicked and state == "Idle": heur = "Euclidean" if heur == "Manhattan" else "Manhattan"
    y_offset += 52
    if draw_btn(px, y_offset, el_w, 42, f"Dynamic Environment: {'ON' if dyn else 'OFF'}", mx, my) and clicked: dyn = not dyn

    y_offset += 65
    pygame.draw.line(win, (60, 65, 85), (px, y_offset - 15), (px + el_w, y_offset - 15), 1)
    
    run_text = "EXECUTE SEARCH" if state == "Idle" else "ABORT OPERATION"
    if draw_btn(px, y_offset, el_w, 45, run_text, mx, my, active=state!="Idle", is_primary=state=="Idle") and clicked:
        if state == "Idle":
            init_search((int(ax+0.5), int(ay+0.5)))
        else:
            state = "Idle"
            status = "Operation Aborted"

    y_offset += 55
    if draw_btn(px, y_offset, el_w, 42, "Clear Data & Reset", mx, my) and clicked:
        path, vis, front = [], [], []
        ax, ay = start
        agent_angle = 0.0
        state = "Idle"
        status = "System Ready"
        nodes_vis = 0
        path_cost = 0

    y_offset += 65
    win.blit(title_font.render("Diagnostics HUD", True, text_col), (px, y_offset))
    pygame.draw.line(win, (60, 65, 85), (px, y_offset + 30), (px + el_w, y_offset + 30), 2)
    
    pygame.draw.rect(win, (15, 18, 25), (px, y_offset + 45, el_w, 130), border_radius=6)
    pygame.draw.rect(win, (55, 60, 80), (px, y_offset + 45, el_w, 130), width=1, border_radius=6)
    
    stat_col = path_col if status in ["Map Created", "System Ready", "Mission Accomplished!"] else (255, 80, 80) if status == "No Path Exists" else (255, 180, 50)
    
    win.blit(bold_font.render("Status:", True, text_muted), (px + 20, y_offset + 60))
    win.blit(bold_font.render(status, True, stat_col), (px + 85, y_offset + 60))
    
    win.blit(font.render(f"Nodes Visited: {nodes_vis}", True, text_col), (px + 20, y_offset + 95))
    win.blit(font.render(f"Path Efficiency: {path_cost} steps", True, text_col), (px + 20, y_offset + 120))
    win.blit(font.render(f"Compute Time: {exec_time:.2f} ms", True, text_col), (px + 20, y_offset + 145))

    pygame.display.update()

pygame.quit()