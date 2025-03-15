import numpy as np
import random
from craft_algorithm import CRAFTAlgorithm
 
class CRAFTExample(CRAFTAlgorithm):
    """Example implementation of CRAFT Algorithm with predefined values"""
    
    def get_inputs(self):
        """Override to provide predefined inputs"""
        print("=== CRAFT Algorithm Example ===")
        
        # Predefined total area (rectangular, 25x15 instead of 20x15)
        # Increased width to ensure enough space for all departments
        self.width = 25
        self.height = 15
        self.total_area = self.width * self.height
        print(f"Total area: {self.total_area} square units (width={self.width}, height={self.height})")
        
        # Predefined departments
        self.department_names = ["Assembly", "Machining", "Painting", "Packaging", "Storage"]
        self.department_areas = [80, 60, 50, 45, 40]
        self.num_departments = len(self.department_names)
        
        # Print department information
        print("\nDepartment information:")
        total_dept_area = 0
        for i, (name, area) in enumerate(zip(self.department_names, self.department_areas)):
            print(f"Department {i+1}: {name}, Area: {area}")
            total_dept_area += area
        
        print(f"\nTotal department area: {total_dept_area} of {self.total_area} available")
        
        # Check if total department area exceeds available area
        if total_dept_area > self.total_area:
            print("Warning: Total department area exceeds available space.")
            scale_factor = self.total_area / total_dept_area
            self.department_areas = [area * scale_factor for area in self.department_areas]
            print("Department areas have been scaled down.")
 
    def generate_flow_matrix(self):
        """Override to provide a predefined flow matrix or use fixed seed"""
        # Set a fixed seed for reproducible results
        random.seed(42)
        
        # Generate flow matrix with random values between 1-10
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
 
 
if __name__ == "__main__":
    # Run the example
    example = CRAFTExample()
    example.run()
    
    # Note: The run() method from the parent class will call:
    # - get_inputs() (overridden to use predefined values)
    # - generate_flow_matrix() (overridden to use fixed seed)
    # - create_initial_layout() (inherited from parent)
    # - optimize_layout() (inherited from parent)
    # - visualize_layout() (inherited from parent) 