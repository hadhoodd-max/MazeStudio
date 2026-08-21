import random
from collections import deque
import math

class MazeGenerator:
    def __init__(self, width=15, height=15, shape="rect", direction="center_out"):
        self.shape = shape
        self.direction = direction
        self.width = width if width % 2 != 0 else width + 1
        self.height = height if height % 2 != 0 else height + 1
        self.grid = []
        self.solution_path = []
        self.rings = 9

    def generate(self):
        if self.shape == "circular":
            return self._generate_circular_maze()
        else:
            return self._generate_rect_maze()

    def _generate_rect_maze(self):
        self.grid = [[1 for _ in range(self.width)] for _ in range(self.height)]
        start_r, start_c = 1, 1
        self.grid[start_r][start_c] = 0
        stack = [(start_r, start_c)]
        while stack:
            r, c = stack[-1]
            neighbors = []
            directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 < nr < self.height - 1 and 0 < nc < self.width - 1:
                    if self.grid[nr][nc] == 1:
                        neighbors.append((nr, nc, dr, dc))
            if neighbors:
                nr, nc, dr, dc = random.choice(neighbors)
                self.grid[r + dr // 2][c + dc // 2] = 0
                self.grid[nr][nc] = 0
                stack.append((nr, nc))
            else:
                stack.pop()
        self.grid[1][0] = 0  
        self.grid[self.height - 2][self.width - 1] = 0  
        self.solution_path = self._find_rect_solution((1, 0), (self.height - 2, self.width - 1))
        return self.grid, self.solution_path

    def _generate_circular_maze(self):
        # استخدام مضاعفات قوى 2 لضمان الربط الرياضي الصحيح ومنع KeyError
        cells_per_ring = [1, 8, 16, 16, 32, 32, 64, 64, 64]
        self.rings = len(cells_per_ring)
        wall_rings = {}
        for r in range(self.rings):
            for c in range(cells_per_ring[r]):
                wall_rings[(r, c)] = {'outer': True, 'cw': True}

        visited = set()
        stack = [(0, 0)]
        visited.add((0, 0))

        while stack:
            curr_r, curr_c = stack[-1]
            num_cells = cells_per_ring[curr_r]
            neighbors = []
            potential = []
            
            # الخارج (Moving to larger ring)
            if curr_r < self.rings - 1:
                next_cells_count = cells_per_ring[curr_r + 1]
                ratio = next_cells_count // num_cells
                for nc in range(curr_c * ratio, (curr_c + 1) * ratio):
                    potential.append((curr_r + 1, nc, 'inner'))
            
            # الداخل (Moving to smaller ring)
            if curr_r > 0:
                prev_cells_count = cells_per_ring[curr_r - 1]
                ratio = num_cells // prev_cells_count
                potential.append((curr_r - 1, curr_c // ratio, 'outer'))
            
            # يمين ويسار (Rotation)
            potential.append((curr_r, (curr_c + 1) % num_cells, 'cw'))
            potential.append((curr_r, (curr_c - 1 + num_cells) % num_cells, 'ccw'))

            for nr, nc, w_type in potential:
                if (nr, nc) not in visited:
                    neighbors.append((nr, nc, w_type))

            if neighbors:
                # إعطاء أولوية للحركة الدورانية (cw, ccw) لزيادة تعقيد المتاهة ومنع الخطوط المستقيمة
                # نختار حركة دورانية بنسبة 60% إذا كانت متاحة
                rotational = [n for n in neighbors if n[2] in ['cw', 'ccw']]
                if rotational and random.random() < 0.6:
                    nr, nc, w_type = random.choice(rotational)
                else:
                    nr, nc, w_type = random.choice(neighbors)
                
                if w_type == 'inner':
                    wall_rings[(curr_r, curr_c)]['outer'] = False
                elif w_type == 'outer':
                    wall_rings[(nr, nc)]['outer'] = False
                elif w_type == 'cw':
                    wall_rings[(curr_r, curr_c)]['cw'] = False
                elif w_type == 'ccw':
                    wall_rings[(curr_r, (curr_c - 1 + num_cells) % num_cells)]['cw'] = False
                
                visited.add((nr, nc))
                stack.append((nr, nc))
            else:
                stack.pop()

        # اختيار مخرج عشوائي
        exit_cell = random.randint(0, cells_per_ring[-1] - 1)
        
        circular_data = {
            'cells_per_ring': cells_per_ring, 
            'walls': wall_rings,
            'exit_cell': exit_cell,
            'direction': self.direction
        }

        if self.direction == "center_out":
            start_node = (0, 0)
            end_node = (self.rings - 1, exit_cell)
        else:
            start_node = (self.rings - 1, exit_cell)
            end_node = (0, 0)

        self.solution_path = self._find_circular_solution(start_node, end_node, circular_data)
        return circular_data, self.solution_path

    def _find_circular_solution(self, start, end, data):
        cells_per_ring = data['cells_per_ring']
        walls = data['walls']
        queue = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            r, c = path[-1]
            if (r, c) == end: return path
            
            num_cells = cells_per_ring[r]
            potential = []
            
            if r < self.rings - 1:
                ratio = cells_per_ring[r + 1] // num_cells
                if not walls[(r, c)]['outer']:
                    for nc in range(c * ratio, (c + 1) * ratio):
                        potential.append((r + 1, nc))
            
            if r > 0:
                ratio = num_cells // cells_per_ring[r - 1]
                if not walls[(r - 1, c // ratio)]['outer']:
                    potential.append((r - 1, c // ratio))
            
            if not walls[(r, c)]['cw']:
                potential.append((r, (c + 1) % num_cells))
            
            left_c = (c - 1 + num_cells) % num_cells
            if not walls[(r, left_c)]['cw']:
                potential.append((r, left_c))
            
            for neighbor in potential:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])
        return []

    def _find_rect_solution(self, start, end):
        queue = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            r, c = path[-1]
            if (r, c) == end: return path
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.height and 0 <= nc < self.width:
                    if self.grid[nr][nc] == 0 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        queue.append(path + [(nr, nc)])
        return []
