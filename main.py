from engine.book import MazeBook

def main():
    print("==========================================")
    print("     IMAGINATION DREAMS - MAZE STUDIO     ")
    print("==========================================")
    
    print("\nSelect Trim Size (Page Size):")
    print("1. 8.5 x 11 inches (Standard KDP)")
    print("2. 6 x 9 inches (Compact KDP)")
    size_choice = input("Enter choice number (default 1): ").strip()
    trim_size = "6x9" if size_choice == "2" else "8.5x11"
    
    print("\nSelect Maze Shape:")
    print("1. Rectangular (Standard Grid)")
    print("2. Circular / Polar (Concentric Rings)")
    shape_choice = input("Enter choice number (default 1): ").strip()
    shape = "circular" if shape_choice == "2" else "rect"
    
    direction = "center_out"
    if shape == "circular":
        print("\nSelect Circular Maze Direction:")
        print("1. Center to Outside (Start in center, exit outside)")
        print("2. Outside to Center (Start outside, reach center)")
        dir_choice = input("Enter choice number (default 1): ").strip()
        direction = "out_to_center" if dir_choice == "2" else "center_out"
    
    print("\nSelect Difficulty Level:")
    print("1. Easy (Kids - wide paths)")
    print("2. Medium (Standard - balanced)")
    print("3. Hard (Experts - complex)")
    diff_choice = input("Enter choice number (default 2): ").strip()
    
    difficulty = "Medium"
    if diff_choice == "1":
        difficulty = "Easy"
    elif diff_choice == "3":
        difficulty = "Hard"
        
    try:
        puzzles_count = int(input("Enter total puzzles count (e.g., 50): ").strip() or "50")
    except ValueError:
        puzzles_count = 50

    filename = f"Imagination_Dreams_Mazes_{shape.title()}_{difficulty}_{trim_size.replace('.', '')}_{puzzles_count}.pdf"
    
    print(f"\nGenerating '{shape}' Maze book ({difficulty}, {trim_size}, direction: {direction}) with {puzzles_count} puzzles...")
    book = MazeBook(trim_size=trim_size)
    book.generate_book(difficulty=difficulty, shape=shape, direction=direction, total_puzzles=puzzles_count, filename=filename)
    print("\nDone! You can find your PDF in the 'output' folder.")

if __name__ == "__main__":
    main()
