import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import random
from typing import List, Tuple, Dict
import math
 
class CRAFTAlgorithm:
    def __init__(self):
        self.total_area = None
        self.width = None
        self.height = None
        self.num_departments = None
        self.department_areas = []
        self.department_names = []
        self.flow_matrix = None
        self.current_layout = None
        self.department_locations = {}
        self.centers_of_gravity = {}
        self.grid_size = 1
        self.best_cost = float('inf')
        self.best_layout = None
        
    def get_inputs(self):
        """Get user inputs for the facility layout problem"""
        print("=== CRAFT Algorithm Implementation ===")
        
        # Get total area dimensions
        area_type = input("Is the total area square or rectangular? (s/r): ").lower()
        if area_type == 's':
            side = float(input("Enter the side length of the square area: "))
            self.width = side
            self.height = side
        else:
            self.width = float(input("Enter the width of the rectangular area: "))
            self.height = float(input("Enter the height of the rectangular area: "))
        
        self.total_area = self.width * self.height
        print(f"Total area: {self.total_area} square units")
        
        # Get departments information
        self.num_departments = int(input("Enter the number of departments: "))
        total_dept_area = 0
        
        for i in range(self.num_departments):
            dept_name = input(f"Enter name for department {i+1}: ")
            dept_area = float(input(f"Enter area for department {dept_name}: "))
            self.department_names.append(dept_name)
            self.department_areas.append(dept_area)
            total_dept_area += dept_area
        
        # Check if total department area exceeds available area
        if total_dept_area > self.total_area:
            print("Warning: Total department area exceeds available space.")
            print(f"Available area: {self.total_area}, Total department area: {total_dept_area}")
            adjust = input("Would you like to scale down the department areas? (y/n): ").lower()
            if adjust == 'y':
                scale_factor = self.total_area / total_dept_area
                self.department_areas = [area * scale_factor for area in self.department_areas]
                print("Department areas have been scaled down.")
            else:
                print("Proceeding with oversized departments. Layout may not be optimal.")
    
    def generate_flow_matrix(self):
        """Generate random flow matrix with values between 1-10"""
        self.flow_matrix = np.zeros((self.num_departments, self.num_departments))
        
        for i in range(self.num_departments):
            for j in range(self.num_departments):
                if i != j:
                    # Generate random flow values (1-10)
                    self.flow_matrix[i][j] = random.randint(1, 10)
        
        print("\nGenerated Flow Matrix (Material Quantities between Departments):")
        for i in range(self.num_departments):
            for j in range(self.num_departments):
                print(f"{int(self.flow_matrix[i][j]):3}", end=" ")
            print()
    
    def create_initial_layout(self):
        """Create initial layout based on department areas"""
        # Create a grid representation of the facility
        grid_width = int(self.width * self.grid_size)
        grid_height = int(self.height * self.grid_size)
        self.current_layout = np.zeros((grid_height, grid_width), dtype=int)
        
        # Sort departments by area (largest first)
        sorted_indices = np.argsort(self.department_areas)[::-1]
        
        # Try the improved row-based placement algorithm
        placed_departments, unplaced_departments = self._place_departments_row_based(sorted_indices, grid_width, grid_height)
        
        # If there are still unplaced departments, try the spiral-based placement
        if unplaced_departments and len(placed_departments) < self.num_departments // 2:
            print("\nRetrying layout with alternate placement strategy...")
            self.department_locations = {}  # Reset department locations
            self.current_layout = np.zeros((grid_height, grid_width), dtype=int)  # Reset layout
            placed_departments, unplaced_departments = self._place_departments_spiral(sorted_indices, grid_width, grid_height)
        
        # Report on placement results
        placed_area = sum(self.department_areas[i-1] for i in placed_departments)
        
        if unplaced_departments:
            print("\nWarning: The following departments could not be placed due to space constraints:")
            for dept_id in unplaced_departments:
                print(f"  - {self.department_names[dept_id-1]}")
            
            if len(placed_departments) < 2:
                print("\nCritical: Not enough departments were placed for the CRAFT algorithm to work.")
                print("Consider reducing department areas or increasing the total area.")
        
        # Calculate centers of gravity
        self.calculate_centers_of_gravity()
        
        # Store the initial layout as the best layout so far
        self.best_layout = self.current_layout.copy()
        self.best_cost = self.calculate_total_cost()
        
        print(f"\nInitial layout created. Placed {len(placed_departments)} of {self.num_departments} departments.")
        print(f"Placed area: {placed_area:.1f} of {self.total_area:.1f} square units ({placed_area/self.total_area*100:.1f}%).")
    
    def _place_departments_row_based(self, sorted_indices, grid_width, grid_height):
        """Place departments using row-based placement strategy"""
        placed_departments = []
        unplaced_departments = []
        
        current_row = 0
        current_col = 0
        max_height_in_row = 0
        
        for idx in sorted_indices:
            dept_area = self.department_areas[idx]
            dept_id = idx + 1  # Department IDs start from 1
            
            # Calculate dimensions of this department (try to make it square-ish)
            dept_width = max(1, int(math.sqrt(dept_area) * self.grid_size))
            dept_height = max(1, int(dept_area / dept_width * self.grid_size))
            
            # Try to place in current row
            if current_col + dept_width > grid_width:
                # Move to next row if it doesn't fit in current row
                current_row += max_height_in_row
                current_col = 0
                max_height_in_row = 0
            
            # Check if there's enough vertical space
            if current_row + dept_height > grid_height:
                # Try to adjust dimensions to fit the remaining height
                remaining_height = grid_height - current_row
                
                if remaining_height <= 0:
                    # No space left, cannot place this department
                    unplaced_departments.append(dept_id)
                    continue
                
                # Adjust dimensions
                if dept_area > remaining_height:  # Need to make wider to fit area
                    dept_width = max(1, int(dept_area / remaining_height * self.grid_size))
                    dept_height = remaining_height
                else:
                    # Just use the remaining height
                    dept_height = min(dept_height, remaining_height)
                
                # Check if width fits
                if current_col + dept_width > grid_width:
                    # Try to make narrower and taller
                    dept_width = grid_width - current_col
                    if dept_width <= 0:
                        # No space left horizontally
                        unplaced_departments.append(dept_id)
                        continue
                    
                    dept_height = min(remaining_height, max(1, int(dept_area / dept_width * self.grid_size)))
                    
                    if dept_height <= 0 or dept_width * dept_height < dept_area * 0.5:
                        # Not enough space to reasonably represent this department
                        unplaced_departments.append(dept_id)
                        continue
            
            # If we got here, we can place the department
            # Place department in the layout
            for i in range(current_row, min(current_row + dept_height, grid_height)):
                for j in range(current_col, min(current_col + dept_width, grid_width)):
                    if i < grid_height and j < grid_width:
                        self.current_layout[i, j] = dept_id
            
            # Store department location
            self.department_locations[dept_id] = {
                'x1': current_col / self.grid_size,
                'y1': current_row / self.grid_size,
                'x2': min(current_col + dept_width, grid_width) / self.grid_size,
                'y2': min(current_row + dept_height, grid_height) / self.grid_size
            }
            
            placed_departments.append(dept_id)
            
            # Update max height in current row
            max_height_in_row = max(max_height_in_row, dept_height)
            
            # Move to next position
            current_col += dept_width
        
        return placed_departments, unplaced_departments
    
    def _place_departments_spiral(self, sorted_indices, grid_width, grid_height):
        """Place departments using a spiral pattern (outward from center)"""
        placed_departments = []
        unplaced_departments = []
        
        # Calculate the center of the grid
        center_x = grid_width // 2
        center_y = grid_height // 2
        
        # Define the spiral pattern (directions to move: right, down, left, up)
        dx = [1, 0, -1, 0]
        dy = [0, 1, 0, -1]
        
        for idx in sorted_indices:
            dept_area = self.department_areas[idx]
            dept_id = idx + 1  # Department IDs start from 1
            
            # Try different aspect ratios to find the best fit
            best_placement = None
            best_empty_cells = float('inf')
            
            # Try different shapes (wide, tall, square)
            aspect_ratios = [0.5, 1.0, 2.0]
            for ratio in aspect_ratios:
                dept_width = max(1, int(math.sqrt(dept_area * ratio) * self.grid_size))
                dept_height = max(1, int(dept_area / dept_width * self.grid_size))
                
                # Try placing the department at different starting positions
                for start_direction in range(4):  # Try all four directions
                    direction = start_direction
                    steps = 1  # Start with one step
                    x = center_x
                    y = center_y
                    
                    placed = False
                    attempts = 0
                    
                    while attempts < 50:  # Limit attempts to avoid infinite loops
                        attempts += 1
                        
                        # Check if the department fits at this position
                        can_place = True
                        for i in range(dept_height):
                            for j in range(dept_width):
                                check_y = y + i
                                check_x = x + j
                                if (check_y < 0 or check_y >= grid_height or 
                                    check_x < 0 or check_x >= grid_width or 
                                    self.current_layout[check_y, check_x] != 0):
                                    can_place = False
                                    break
                            if not can_place:
                                break
                        
                        if can_place:
                            # Calculate how many empty cells would be in the department
                            actual_area = dept_width * dept_height
                            empty_cells = actual_area - (dept_area * (self.grid_size ** 2))
                            
                            if empty_cells < best_empty_cells:
                                best_empty_cells = empty_cells
                                best_placement = {
                                    'x': x,
                                    'y': y,
                                    'width': dept_width,
                                    'height': dept_height
                                }
                            
                            placed = True
                            break
                        
                        # Move to the next position in the spiral
                        for _ in range(steps):
                            x += dx[direction]
                            y += dy[direction]
                            
                            # If we've gone out of bounds, break and try a different direction
                            if (x < 0 or x + dept_width > grid_width or 
                                y < 0 or y + dept_height > grid_height):
                                break
                        
                        # Change direction
                        direction = (direction + 1) % 4
                        
                        # Increase steps every half turn
                        if direction % 2 == 0:
                            steps += 1
            
            # Place the department using the best placement found
            if best_placement:
                x = best_placement['x']
                y = best_placement['y']
                dept_width = best_placement['width']
                dept_height = best_placement['height']
                
                # Place department in the layout
                for i in range(dept_height):
                    for j in range(dept_width):
                        if (y + i < grid_height and x + j < grid_width):
                            self.current_layout[y + i, x + j] = dept_id
                
                # Store department location
                self.department_locations[dept_id] = {
                    'x1': x / self.grid_size,
                    'y1': y / self.grid_size,
                    'x2': (x + dept_width) / self.grid_size,
                    'y2': (y + dept_height) / self.grid_size
                }
                
                placed_departments.append(dept_id)
            else:
                unplaced_departments.append(dept_id)
        
        return placed_departments, unplaced_departments
    
    def calculate_centers_of_gravity(self):
        """Calculate the center of gravity for each department"""
        for dept_id in range(1, self.num_departments + 1):
            loc = self.department_locations.get(dept_id)
            if loc:
                center_x = (loc['x1'] + loc['x2']) / 2
                center_y = (loc['y1'] + loc['y2']) / 2
                self.centers_of_gravity[dept_id] = (center_x, center_y)
    
    def calculate_distance(self, dept1: int, dept2: int) -> float:
        """Calculate the rectilinear distance between departments"""
        if dept1 not in self.centers_of_gravity or dept2 not in self.centers_of_gravity:
            return float('inf')
            
        c1 = self.centers_of_gravity[dept1]
        c2 = self.centers_of_gravity[dept2]
        
        # Rectilinear distance (Manhattan distance)
        return abs(c1[0] - c2[0]) + abs(c1[1] - c2[1])
    
    def calculate_total_cost(self) -> float:
        """Calculate the total transportation cost of the current layout"""
        total_cost = 0
        for i in range(self.num_departments):
            for j in range(self.num_departments):
                if i != j:
                    dept1 = i + 1  # Department IDs start from 1
                    dept2 = j + 1
                    flow = self.flow_matrix[i][j]
                    distance = self.calculate_distance(dept1, dept2)
                    total_cost += flow * distance
        
        return total_cost
    
    def swap_departments(self, dept1: int, dept2: int):
        """Swap two departments in the layout"""
        # Check if both departments exist in the layout
        if dept1 not in self.department_locations or dept2 not in self.department_locations:
            return False  # Cannot swap if one of the departments wasn't placed
            
        # Make a copy of the current layout
        new_layout = self.current_layout.copy()
        
        # Replace department IDs in the layout
        new_layout[new_layout == dept1] = -1  # Temporary value
        new_layout[new_layout == dept2] = dept1
        new_layout[new_layout == -1] = dept2
        
        # Update the layout
        self.current_layout = new_layout
        
        # Swap department locations
        temp_loc = self.department_locations[dept1].copy()
        self.department_locations[dept1] = self.department_locations[dept2].copy()
        self.department_locations[dept2] = temp_loc
        
        # Recalculate centers of gravity
        self.calculate_centers_of_gravity()
        
        return True  # Swap successful
    
    def optimize_layout(self, max_iterations=100):
        """Optimize the layout using CRAFT algorithm"""
        print("\nOptimizing layout using CRAFT algorithm...")
        
        # Check if we have at least two departments placed
        placed_departments = list(self.department_locations.keys())
        if len(placed_departments) < 2:
            print("Not enough departments placed in the layout for optimization.")
            return
            
        iteration = 0
        improvement_found = True
        
        while improvement_found and iteration < max_iterations:
            improvement_found = False
            iteration += 1
            
            current_cost = self.calculate_total_cost()
            
            # Try swapping each pair of departments that are actually placed
            for i, dept1 in enumerate(placed_departments):
                for j, dept2 in enumerate(placed_departments[i+1:], i+1):
                    # Swap departments
                    swap_success = self.swap_departments(dept1, dept2)
                    
                    if not swap_success:
                        continue  # Skip if swap wasn't successful
                    
                    # Calculate new cost
                    new_cost = self.calculate_total_cost()
                    
                    # If cost improved, keep the swap
                    if new_cost < current_cost:
                        current_cost = new_cost
                        improvement_found = True
                        print(f"Iteration {iteration}: Swapped departments {self.department_names[dept1-1]} and {self.department_names[dept2-1]}")
                        print(f"New cost: {new_cost}")
                        
                        # Update best layout if this is better
                        if new_cost < self.best_cost:
                            self.best_cost = new_cost
                            self.best_layout = self.current_layout.copy()
                        
                        # We found an improvement, break and start a new iteration
                        break
                    else:
                        # Swap back as no improvement
                        self.swap_departments(dept1, dept2)
                
                if improvement_found:
                    break
        
        print(f"\nOptimization completed after {iteration} iterations")
        print(f"Final cost: {self.best_cost}")
        
        # Restore the best layout
        self.current_layout = self.best_layout
        
        # Recalculate centers of gravity for the best layout
        self.calculate_centers_of_gravity()
    
    def visualize_layout(self):
        """Visualize the optimized layout with material flow"""
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Set up the plot
        ax.set_xlim(0, self.width)
        ax.set_ylim(0, self.height)
        ax.set_aspect('equal')
        ax.set_title('CRAFT Algorithm - Facility Layout')
        
        # Identify placed and unplaced departments
        placed_dept_ids = list(self.department_locations.keys())
        all_dept_ids = list(range(1, self.num_departments + 1))
        unplaced_dept_ids = [dept_id for dept_id in all_dept_ids if dept_id not in placed_dept_ids]
        
        # Draw departments
        colors = plt.cm.tab20(np.linspace(0, 1, self.num_departments))
        
        # Draw placed departments
        for dept_id in placed_dept_ids:
            loc = self.department_locations.get(dept_id)
            if loc:
                x1, y1 = loc['x1'], loc['y1']
                width = loc['x2'] - loc['x1']
                height = loc['y2'] - loc['y1']
                
                ax.add_patch(patches.Rectangle(
                    (x1, y1), width, height,
                    edgecolor='black',
                    facecolor=colors[dept_id-1],
                    alpha=0.7
                ))
                
                # Add department name and center of gravity
                center_x, center_y = self.centers_of_gravity[dept_id]
                ax.text(center_x, center_y, 
                        f"{self.department_names[dept_id-1]}\nArea: {self.department_areas[dept_id-1]:.1f}",
                        ha='center', va='center', fontsize=8)
        
        # Draw material flow (thicker lines for higher flow)
        max_flow = np.max(self.flow_matrix) if self.flow_matrix.size > 0 else 0
        for i in range(self.num_departments):
            for j in range(i+1, self.num_departments):
                flow = self.flow_matrix[i][j]
                if flow > 0:
                    dept1 = i + 1  # Department IDs start from 1
                    dept2 = j + 1
                    
                    if dept1 in self.centers_of_gravity and dept2 in self.centers_of_gravity:
                        start_x, start_y = self.centers_of_gravity[dept1]
                        end_x, end_y = self.centers_of_gravity[dept2]
                        
                        # Line width based on flow intensity
                        width = 0.5 + (flow / max_flow) * 3
                        
                        ax.plot([start_x, end_x], [start_y, end_y], 
                                color='red', linestyle='-', linewidth=width, alpha=0.5)
                        
                        # Show flow value
                        mid_x = (start_x + end_x) / 2
                        mid_y = (start_y + end_y) / 2
                        ax.text(mid_x, mid_y, f"{int(flow)}", 
                                ha='center', va='center', fontsize=8, 
                                bbox=dict(facecolor='white', alpha=0.7, boxstyle='round,pad=0.2'))
        
        # Add a legend for all departments (including unplaced ones)
        custom_patches = []
        for i in range(self.num_departments):
            dept_id = i + 1
            if dept_id in unplaced_dept_ids:
                # Add a marker for unplaced departments
                label = f"{self.department_names[i]} (Not placed)"
            else:
                label = f"{self.department_names[i]}"
            
            custom_patches.append(patches.Patch(
                color=colors[i], 
                label=label
            ))
        
        ax.legend(handles=custom_patches, loc='upper right', bbox_to_anchor=(1, 1), fontsize=8)
        
        # Add cost information
        ax.text(0.02, 0.98, f"Total Cost: {self.best_cost:.2f}", 
                transform=ax.transAxes, fontsize=10, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Add warning text if there are unplaced departments
        if unplaced_dept_ids:
            unplaced_names = [self.department_names[dept_id-1] for dept_id in unplaced_dept_ids]
            warning_text = "Unplaced departments: " + ", ".join(unplaced_names)
            ax.text(0.5, 0.01, warning_text,
                    transform=ax.transAxes, fontsize=10, color='red',
                    ha='center', va='bottom', 
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig('craft_layout.png', dpi=300)
        plt.show()
 
    def run(self):
        """Run the CRAFT algorithm"""
        self.get_inputs()
        self.generate_flow_matrix()
        self.create_initial_layout()
        self.optimize_layout()
        self.visualize_layout()
 
if __name__ == "__main__":
    craft = CRAFTAlgorithm()
    craft.run() 