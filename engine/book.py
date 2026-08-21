import os
from engine.generator import MazeGenerator
from engine.exporter import MazeExporter

class MazeBook:
    def __init__(self, trim_size="8.5x11"):
        self.trim_size = trim_size

    def generate_book(self, difficulty="Medium", shape="rect", direction="center_out", total_puzzles=50, filename="Maze_Book.pdf"):
        if difficulty == "Easy":
            size = 11
        elif difficulty == "Hard":
            size = 25
        else:
            size = 15

        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, filename)
        exporter = MazeExporter(output_path, self.trim_size)
        all_solutions_data = []

        print(f"Generating {total_puzzles} Mazes ({difficulty} level, {shape} shape, direction: {direction})...")

        for i in range(1, total_puzzles + 1):
            generator = MazeGenerator(width=size, height=size, shape=shape, direction=direction)
            data, solution_path = generator.generate()
            
            all_solutions_data.append((i, data, solution_path))
            
            exporter.draw_maze_page(
                title=f"Maze Adventure - {difficulty} Level ({shape.title()})",
                data=data,
                maze_num=i,
                shape=shape
            )

        batch_size = 4
        for i in range(0, len(all_solutions_data), batch_size):
            batch = all_solutions_data[i:i+batch_size]
            exporter.draw_solutions_page(batch, shape=shape)

        exporter.save()
        print(f"Maze book with visual solutions successfully generated: {output_path}")
