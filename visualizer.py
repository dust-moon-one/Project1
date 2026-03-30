import pygame
import sys
import math
import os

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (220, 220, 220)
RED = (255, 50, 50)      
BLUE = (50, 50, 255)     
GREEN = (50, 200, 50)    
ORANGE = (255, 165, 0)   
YELLOW = (255, 255, 150) 

# --- Config ---
SCREEN_WIDTH = 1300 
SCREEN_HEIGHT = 850
NODE_RADIUS = 28
FONT_SIZE = 22
LEGEND_X = 1000      
TABLE_X = LEGEND_X
TABLE_Y = 350       

class GraphVisualizer:
    def __init__(self, filename):
        self.nodes, self.edges = self.load_graph(filename)
        self.n = len(self.nodes)
        self.adj = [[] for _ in range(self.n + 1)]
        for u, v in self.edges:
            self.adj[u].append(v)
            self.adj[v].append(u)

        self.dfn = [0] * (self.n + 1)
        self.low = [0] * (self.n + 1)
        self.timer = 0
        
        self.node_positions = self.calculate_node_positions()
        self.steps = [] 
        self.current_step_idx = -1
        self.visited_nodes = set()
        self.tree_edges = set()
        self.back_edges = set()
        self.current_node = None
        self.found_bridges_visual = set()

        self.precompute_dfs()

    def load_graph(self, filename):
        if not os.path.exists(filename):
            print(f"Error: {filename} not found.")
            sys.exit(1)
        with open(filename, 'r') as f:
            lines = [line for line in f.readlines() if line.strip()]
        line1 = lines[0].split()
        n = int(line1[0])
        m = int(line1[1])
        nodes = list(range(1, n + 1))
        edges = []
        for i in range(1, len(lines)):
            parts = lines[i].split()
            if len(parts) >= 2:
                u, v = map(int, parts[:2])
                edges.append((u, v))
        return nodes, edges

    def calculate_node_positions(self):
        positions = {}
        center_x = (SCREEN_WIDTH - 400) // 2
        center_y = SCREEN_HEIGHT // 2
        radius = 300
        for i, node in enumerate(self.nodes):
            angle = 2 * math.pi * i / self.n - math.pi/2
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            positions[node] = (int(x), int(y))
        return positions


    def precompute_dfs(self):
        tmp_dfn = [0] * (self.n + 1)
        tmp_low = [0] * (self.n + 1)
        tmp_timer = 0

        def dfs(u, p):
            nonlocal tmp_timer
            tmp_timer += 1
            tmp_dfn[u] = tmp_low[u] = tmp_timer
            
            self.steps.append({
                'desc': f"Discover Node {u}: dfn={tmp_dfn[u]}, low={tmp_low[u]}",
                'node': u, 'type': 'discover', 'dfn_val': tmp_dfn[u], 'low_val': tmp_low[u]
            })

            for v in self.adj[u]:
                # Pathway 1: Is v my parent?
                if v == p: continue
                # Pathway 2: Is v already visited? (Back-edge found!)
                if tmp_dfn[v] != 0:
                    old_low = tmp_low[u]
                    tmp_low[u] = min(tmp_low[u], tmp_dfn[v])
                    self.steps.append({
                        'desc': f"Back-edge ({u}->{v}): low[{u}]=min({old_low}, dfn[{v}]={tmp_dfn[v]})={tmp_low[u]}",
                        'edge': (u, v), 'type': 'back_edge', 'u': u, 'new_low': tmp_low[u]
                    })

            for v in self.adj[u]:
                if v == p: continue
                # Pathway 3: Is v unvisited? (RECURSE)
                if tmp_dfn[v] == 0:
                    self.steps.append({
                        'desc': f"DFS explores Tree Edge ({u} -> {v})",
                        'edge': (u, v), 'type': 'tree_edge', 'curr': u
                    })
                    dfs(v, u)

                    old_low = tmp_low[u]
                    tmp_low[u] = min(tmp_low[u], tmp_low[v])
                    is_bridge = tmp_low[v] > tmp_dfn[u]
                    
                    msg = f"Backtrack {v}->{u}: low[{u}]=min({old_low}, {tmp_low[v]})={tmp_low[u]}"
                    if is_bridge: msg += " | BRIDGE FOUND!"
                    
                    self.steps.append({
                        'desc': msg, 'node': u, 'type': 'backtrack', 'u': u, 'v': v, 
                        'new_low': tmp_low[u], 'is_bridge': is_bridge
                    })

        for i in range(1, self.n + 1):
            if tmp_dfn[i] == 0: dfs(i, -1)
        self.steps.append({'desc': "DFS Finished. All bridges identified.", 'type': 'end'})

    def next_step(self):
        if self.current_step_idx < len(self.steps) - 1:
            self.current_step_idx += 1
            step = self.steps[self.current_step_idx]
            if step['type'] == 'discover':
                u = step['node']
                self.current_node, self.dfn[u], self.low[u] = u, step['dfn_val'], step['low_val']
                self.visited_nodes.add(u)
            elif step['type'] == 'tree_edge':
                self.tree_edges.add(tuple(sorted(step['edge'])))
                self.current_node = step['curr']
            elif step['type'] == 'back_edge':
                self.back_edges.add(tuple(sorted(step['edge'])))
                self.low[step['u']], self.current_node = step['new_low'], step['u']
            elif step['type'] == 'backtrack':
                self.current_node, self.low[step['u']] = step['u'], step['new_low']
                if step['is_bridge']: self.found_bridges_visual.add(tuple(sorted((step['u'], step['v']))))
            elif step['type'] == 'end': self.current_node = None

    def draw(self, screen, font):
        screen.fill(WHITE)
        for u, v in self.edges:
            edge = tuple(sorted((u, v)))
            color, width = GRAY, 2
            if edge in self.found_bridges_visual: color, width = RED, 6
            elif edge in self.tree_edges: color, width = GREEN, 4
            elif edge in self.back_edges: color, width = ORANGE, 3
            pygame.draw.line(screen, color, self.node_positions[u], self.node_positions[v], width)

        for node, pos in self.node_positions.items():
            bg = YELLOW if node == self.current_node else (BLUE if node in self.visited_nodes else WHITE)
            pygame.draw.circle(screen, bg, pos, NODE_RADIUS)
            pygame.draw.circle(screen, RED if node == self.current_node else BLACK, pos, NODE_RADIUS, 3)
            label = font.render(str(node), True, WHITE if bg == BLUE else BLACK)
            screen.blit(label, label.get_rect(center=pos))
            if self.dfn[node] > 0:
                info = font.render(f"d:{self.dfn[node]} l:{self.low[node]}", True, BLACK)
                screen.blit(info, info.get_rect(center=(pos[0], pos[1] + NODE_RADIUS + 22)))
        self.draw_ui(screen, font)

    def draw_ui(self, screen, font):
        # Legend
        title_f = pygame.font.SysFont('Arial', 26, bold=True)
        screen.blit(title_f.render("Legend", True, BLACK), (LEGEND_X, 40))
        legends = [(YELLOW, "Active Node"), (BLUE, "Visited Node"), (GREEN, "Tree Edge"), (ORANGE, "Back Edge"), (RED, "BRIDGE")]
        for i, (col, txt) in enumerate(legends):
            y = 90 + i * 45
            if i < 2: 
                pygame.draw.circle(screen, col, (LEGEND_X + 15, y + 12), 12)
                pygame.draw.circle(screen, BLACK, (LEGEND_X + 15, y + 12), 12, 2)
            else: pygame.draw.line(screen, col, (LEGEND_X, y+12), (LEGEND_X+30, y+12), 5 if col==RED else 3)
            screen.blit(font.render(txt, True, BLACK), (LEGEND_X + 45, y))

        # Table
        screen.blit(font.render("Node | dfn | low", True, BLACK), (TABLE_X, TABLE_Y))
        pygame.draw.line(screen, BLACK, (TABLE_X, TABLE_Y + 35), (TABLE_X + 220, TABLE_Y + 35), 2)
        for i, n in enumerate(self.nodes):
            y = TABLE_Y + 45 + i * 36
            row = font.render(f"  {n:2}  |  {self.dfn[n] if self.dfn[n]>0 else '-':2}  |  {self.low[n] if self.low[n]>0 else '-':2}", True, RED if n==self.current_node else BLACK)
            screen.blit(row, (TABLE_X, y))

        # Msg
        msg = self.steps[self.current_step_idx]['desc'] if self.current_step_idx >= 0 else "Press SPACE to start"
        is_br = self.current_step_idx >= 0 and self.steps[self.current_step_idx].get('is_bridge', False)
        screen.blit(pygame.font.SysFont('Arial', 28, bold=True).render(msg, True, RED if is_br else BLACK), (50, SCREEN_HEIGHT - 60))

def setup_files():
    # 自动创建演示文件
    test_content = "5 5\n1 2\n3 4\n1 3\n4 5\n2 3"
    complex_content = "10 13\n1 2\n2 3\n3 4\n4 1\n3 5\n5 6\n6 3\n1 7\n7 8\n9 10\n10 9\n1 3\n4 2"
    with open('test.txt', 'w') as f: f.write(test_content)
    with open('complex.txt', 'w') as f: f.write(complex_content)

def main():
    setup_files()
    pygame.init()
    filename = 'test.txt'
    if '--complex' in sys.argv: filename = 'complex.txt'
    elif '--test' in sys.argv: filename = 'test.txt'

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(f"Tarjan Visualizer - {filename}")
    viz = GraphVisualizer(filename)
    font = pygame.font.SysFont('Arial', FONT_SIZE)
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE: viz.next_step()
        viz.draw(screen, font)
        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()