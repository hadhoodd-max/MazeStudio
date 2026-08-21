import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import math

class MazeExporter:
    def __init__(self, filename, trim_size="8.5x11"):
        self.filename = filename
        self.trim_size = trim_size
        if trim_size == "8.5x11":
            self.width, self.height = 8.5 * 72, 11 * 72
        else:
            self.width, self.height = 6 * 72, 9 * 72
            
        self.canvas = canvas.Canvas(filename, pagesize=(self.width, self.height))

    def save(self):
        self.canvas.save()

    def draw_maze_page(self, title, data, maze_num, shape="rect"):
        self.canvas.setFont("Helvetica-Bold", 18)
        self.canvas.drawCentredString(self.width / 2, self.height - 50, title)
        
        self.canvas.setFont("Helvetica", 12)
        self.canvas.drawCentredString(self.width / 2, self.height - 75, f"Maze #{maze_num} - Find your way out!")

        if shape == "circular":
            self._draw_circular_maze(data, maze_num, is_solution=False)
        else:
            self._draw_rect_maze(data, maze_num, is_solution=False)

        self.canvas.setFont("Helvetica-Oblique", 9)
        self.canvas.drawCentredString(self.width / 2, 30, "Imagination Dreams - Activity Series")
        self.canvas.showPage()

    def _draw_rect_maze(self, grid, maze_num, is_solution=False, mini=False, origin=(0,0)):
        rows = len(grid)
        cols = len(grid[0])
        
        if mini:
            cell_size = 6 if self.trim_size == "8.5x11" else 4.5
            start_x, start_y = origin
        else:
            max_size = min(self.width - 100, self.height - 180)
            cell_size = max_size / max(rows, cols)
            maze_width = cols * cell_size
            maze_height = rows * cell_size
            start_x = (self.width - maze_width) / 2
            start_y = (self.height - 110 - maze_height) / 2 + 20

        self.canvas.setStrokeColor(colors.black)
        self.canvas.setLineWidth(0.8 if not mini else 0.4)

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    self.canvas.rect(
                        start_x + c * cell_size,
                        start_y + (rows - 1 - r) * cell_size,
                        cell_size,
                        cell_size,
                        fill=1,
                        stroke=0
                    )

        if not mini:
            self.canvas.setFont("Helvetica-Bold", 10)
            self.canvas.setFillColor(colors.red)
            self.canvas.drawString(start_x - 30, start_y + (rows - 2) * cell_size + cell_size / 3, "START")
            self.canvas.setFillColor(colors.green)
            self.canvas.drawString(start_x + cols * cell_size + 5, start_y, "EXIT")
            self.canvas.setFillColor(colors.black)

    def _draw_circular_maze(self, circular_data, maze_num, is_solution=False, mini=False, origin=(0,0), solution_path=None):
        cells_per_ring = circular_data['cells_per_ring']
        walls = circular_data['walls']
        exit_cell = circular_data['exit_cell']
        direction = circular_data['direction']
        rings = len(cells_per_ring)

        if mini:
            center_x, center_y = origin
            max_radius = 55 if self.trim_size == "8.5x11" else 40
        else:
            center_x = self.width / 2
            center_y = self.height / 2 + 10
            max_radius = min(self.width, self.height) / 2 - 90

        ring_width = max_radius / rings
        self.canvas.setStrokeColor(colors.black)
        self.canvas.setLineWidth(0.8 if not mini else 0.4)

        # رسم الجدران
        for r in range(rings):
            num_cells = cells_per_ring[r]
            r_inner = r * ring_width
            r_outer = (r + 1) * ring_width

            for c in range(num_cells):
                angle_start = c * (2 * math.pi / num_cells)
                angle_end = (c + 1) * (2 * math.pi / num_cells)
                cell_walls = walls.get((r, c), {'outer': True, 'cw': True})

                # فتحة المخرج (الجدار الخارجي للحلقة الأخيرة)
                is_exit_opening = (r == rings - 1 and c == exit_cell)
                
                # فتحة المركز (الجدار الداخلي للحلقة الأولى)
                is_center_opening = (r == 0)

                if cell_walls['outer'] and r < rings - 1 and not is_exit_opening:
                    steps = 12
                    for i in range(steps):
                        a1 = angle_start + i * (angle_end - angle_start) / steps
                        a2 = angle_start + (i + 1) * (angle_end - angle_start) / steps
                        self.canvas.line(center_x + r_outer * math.cos(a1), center_y + r_outer * math.sin(a1),
                                         center_x + r_outer * math.cos(a2), center_y + r_outer * math.sin(a2))

                if cell_walls['cw']:
                    # لا نرسم جدار شعاعي إذا كان يغلق المركز تماماً (اختياري)
                    self.canvas.line(center_x + r_inner * math.cos(angle_end), center_y + r_inner * math.sin(angle_end),
                                     center_x + r_outer * math.cos(angle_end), center_y + r_outer * math.sin(angle_end))

        # رسم الدائرة الخارجية مع فتحة واسعة للمخرج
        num_cells_last = cells_per_ring[-1]
        for c in range(num_cells_last):
            if c == exit_cell: continue
            a1 = c * (2 * math.pi / num_cells_last)
            a2 = (c + 1) * (2 * math.pi / num_cells_last)
            self.canvas.line(center_x + max_radius * math.cos(a1), center_y + max_radius * math.sin(a1),
                             center_x + max_radius * math.cos(a2), center_y + max_radius * math.sin(a2))

        # رسم مسار الحل باللون الأحمر (أكثر سمكاً)
        if is_solution and solution_path:
            self.canvas.setStrokeColor(colors.red)
            self.canvas.setLineWidth(2.0 if not mini else 1.2)
            p = self.canvas.beginPath()
            for i, (r, c) in enumerate(solution_path):
                num_cells = cells_per_ring[r]
                radius = (r + 0.5) * ring_width
                angle = (c + 0.5) * (2 * math.pi / num_cells)
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                if i == 0: p.moveTo(x, y)
                else: p.lineTo(x, y)
            self.canvas.drawPath(p, stroke=1, fill=0)
            self.canvas.setStrokeColor(colors.black)

        # إضافة سهم يشير للمدخل بدلاً من الكلمات
        if not mini:
            exit_angle = (exit_cell + 0.5) * (2 * math.pi / cells_per_ring[-1])
            if direction == "center_out":
                # سهم يشير للخارج عند المخرج
                ex = center_x + (max_radius + 5) * math.cos(exit_angle)
                ey = center_y + (max_radius + 5) * math.sin(exit_angle)
                self._draw_arrow(ex, ey, exit_angle, colors.green)
            else:
                # سهم يشير للداخل عند المخرج
                ex = center_x + (max_radius + 25) * math.cos(exit_angle)
                ey = center_y + (max_radius + 25) * math.sin(exit_angle)
                self._draw_arrow(ex, ey, exit_angle + math.pi, colors.red)

    def _draw_arrow(self, x, y, angle, color):
        self.canvas.setStrokeColor(color)
        self.canvas.setFillColor(color)
        self.canvas.setLineWidth(2)
        
        size = 10
        # رأس السهم
        p = self.canvas.beginPath()
        p.moveTo(x, y)
        p.lineTo(x - size * math.cos(angle - 0.5), y - size * math.sin(angle - 0.5))
        p.lineTo(x - size * math.cos(angle + 0.5), y - size * math.sin(angle + 0.5))
        p.close()
        self.canvas.drawPath(p, stroke=1, fill=1)

    def draw_solutions_page(self, solutions_batch, shape="rect"):
        self.canvas.setFont("Helvetica-Bold", 18)
        self.canvas.drawCentredString(self.width / 2, self.height - 45, "Puzzle Solutions")
        
        center_x = self.width / 2
        center_y = self.height / 2 + 10
        
        # زيادة المسافات بشكل كبير لمنع التداخل
        gap_x = 150 if self.trim_size == "8.5x11" else 110
        gap_y = 160 if self.trim_size == "8.5x11" else 120
        
        positions = [
            (center_x - gap_x, center_y + gap_y/2), 
            (center_x + 25, center_y + gap_y/2),    
            (center_x - gap_x, center_y - gap_y/2 - 45),   
            (center_x + 25, center_y - gap_y/2 - 45)      
        ]

        for idx, item in enumerate(solutions_batch):
            if idx >= 4: break
            ox, oy = positions[idx]
            
            if shape == "circular":
                maze_num, circular_data, path = item
                mini_radius = 55 if self.trim_size == "8.5x11" else 40
                self.canvas.setFont("Helvetica-Bold", 10)
                self.canvas.drawCentredString(ox + mini_radius, oy + mini_radius * 2 + 12, f"Solution #{maze_num}")
                self._draw_circular_maze(circular_data, maze_num, is_solution=True, mini=True, origin=(ox + mini_radius, oy + mini_radius), solution_path=path)
            else:
                maze_num, grid, path = item
                self.canvas.setFont("Helvetica-Bold", 10)
                rows, cols = len(grid), len(grid[0])
                cell_size = 6 if self.trim_size == "8.5x11" else 4.5
                grid_width = cols * cell_size
                self.canvas.drawCentredString(ox + grid_width/2, oy + rows*cell_size + 12, f"Solution #{maze_num}")
                self._draw_rect_maze(grid, maze_num, is_solution=True, mini=True, origin=(ox, oy))
                
                if path and len(path) > 1:
                    self.canvas.setStrokeColor(colors.red)
                    self.canvas.setLineWidth(1.5)
                    p = self.canvas.beginPath()
                    start_r, start_c = path[0]
                    sx = ox + start_c * cell_size + cell_size / 2
                    sy = oy + (rows - 1 - start_r) * cell_size + cell_size / 2
                    p.moveTo(sx, sy)
                    for r, c in path[1:]:
                        x = ox + c * cell_size + cell_size / 2
                        y = oy + (rows - 1 - r) * cell_size + cell_size / 2
                        p.lineTo(x, y)
                    self.canvas.drawPath(p, stroke=1, fill=0)

        self.canvas.setFont("Helvetica-Oblique", 9)
        self.canvas.drawCentredString(self.width / 2, 30, "Imagination Dreams - Activity Series")
        self.canvas.showPage()
