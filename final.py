#!/usr/bin/env python

"""
Transfer Function Analyzer (RL, RLC, 3rd, 4th Order)

This script calculates and plots the poles of a transfer function
for various circuit types based on user input.
"""

import numpy as np
import matplotlib.pyplot as plt
import cmath # Used for complex number formatting

def get_rl_params():
    """
    Prompts the user for R and L values.
    
    Returns:
        tuple: (R, L) floats.
    """
    print("\nEnter RL Circuit Parameters:")
    while True:
        try:
            R = float(input("Enter R (Ohms): "))
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            
    while True:
        try:
            L = float(input("Enter L (Henrys): "))
            if L == 0:
                print("Error: L cannot be zero.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            
    return R, L

def get_rlc_params():
    """
    Prompts the user for R, L, and C values.
    
    Returns:
        tuple: (R, L, C) floats.
    """
    print("\nEnter RLC Circuit Parameters:")
    while True:
        try:
            R = float(input("Enter R (Ohms): "))
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    while True:
        try:
            L = float(input("Enter L (Henrys): "))
            if L == 0:
                print("Error: L cannot be zero.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    while True:
        try:
            C = float(input("Enter C (Farads): "))
            if C == 0:
                print("Error: C cannot be zero.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            
    return R, L, C

def get_coefficients(order):
    """
    Prompts the user to enter coefficients for a polynomial of a given order.
    (from s^order down to s^0).
    
    Args:
        order (int): The order of the polynomial (e.g., 3 or 4).
        
    Returns:
        list: A list of (order + 1) float coefficients.
    """
    coeffs = []
    print(f"\nEnter the coefficients for the {order}th-order denominator polynomial:")
    print("(e.g., for 1s^3 + 6s^2 + 11s + 6, enter 1, 6, 11, 6)\n")

    for i in range(order, -1, -1):
        while True:
            try:
                prompt = f"Coefficient for s^{i}: "
                val = float(input(prompt))
                
                # The highest-order coefficient cannot be zero
                if i == order and val == 0:
                    print(f"Error: The coefficient for s^{order} cannot be zero.")
                    continue
                
                coeffs.append(val)
                break
            except ValueError:
                print("Invalid input. Please enter a valid number.")
    
    return coeffs

def format_tf(coeffs):
    """
    Formats the denominator coefficients into a readable H(s) string.
    Assumes a numerator of 1.
    
    Args:
        coeffs (list): List of denominator coefficients.
        
    Returns:
        str: A formatted string representation of the transfer function.
    """
    denom_str = ""
    order = len(coeffs) - 1
    
    if not coeffs:
        return "H(s) = N/A"

    # Handle case where coeffs might be [0] or similar, leading to order -1
    if order < 0:
        return f"H(s) = 1 / ({coeffs[0]:.3f})"

    for i, coef in enumerate(coeffs):
        power = order - i
        
        # Skip zero coefficients unless it's the constant term at the end
        if coef == 0 and (power != 0 or i != order):
            continue
        
        # Determine the sign to add
        sign = ""
        if i != 0:
            # Add sign only if it's not the first term
            sign = " + " if coef >= 0 else " - "
        elif coef < 0: # First term is negative
            sign = "-"
            
        c_abs = abs(coef)
        
        # Build the term string
        term = sign
        
        # Add coefficient if it's not 1 (or -1) or if it's the constant term
        # Or if it's the first term and not 1
        if (c_abs != 1 and power != 0) or power == 0 or (i == 0 and c_abs != 1):
             term += f"{c_abs:.3f}"
        elif i == 0 and c_abs == 1 and power != 0:
            pass # Don't print '1' for the very first s^n term
        elif c_abs == 1 and power != 0:
            pass # Don't print '1' for other s^n terms
        
        # Add 's' part
        if power == 1:
            term += "s"
        elif power > 1:
            term += f"s^{power}"
            
        denom_str += term
    
    # Clean up leading " + " if the first coefficient was zero
    denom_str = denom_str.lstrip(' +')
    
    return f"H(s) = 1 / ({denom_str})"

def find_poles(coeffs):
    """
    Calculates the poles (roots) of the polynomial.
    
    Args:
        coeffs (list): List of denominator coefficients.
        
    Returns:
        numpy.ndarray: An array of complex numbers representing the poles.
    """
    if not coeffs:
        return np.array([])
    # numpy.roots finds the roots of a polynomial with coefficients
    # given in descending order of power.
    poles = np.roots(coeffs)
    return poles

def plot_poles(poles):
    """
    Generates a pole-zero map using matplotlib.
    
    Args:
        poles (numpy.ndarray): An array of poles.
    """
    if poles.size == 0:
        print("No poles to plot.")
        return

    # Extract real and imaginary parts
    x = poles.real
    y = poles.imag
    
    fig, ax = plt.subplots(figsize=(8, 8))
    
    # Plot poles as 'x'
    ax.scatter(x, y, marker='x', color='red', s=100, linewidth=2, label='Poles')
    
    # Set plot aesthetics
    ax.set_title('Pole-Zero Map', fontsize=16)
    ax.set_xlabel('Real Axis (σ)', fontsize=12)
    ax.set_ylabel('Imaginary Axis (jω)', fontsize=12)
    
    # Add grid and zero lines
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.axhline(0, color='black', linewidth=0.5)
    ax.axvline(0, color='black', linewidth=0.5)
    
    # Set equal aspect ratio (crucial for s-plane plots)
    ax.set_aspect('equal')
    
    # Adjust plot limits to make sure poles aren't on the edge
    padding_x = max(1, np.max(np.abs(x)) * 0.2)
    padding_y = max(1, np.max(np.abs(y)) * 0.2)
    ax.set_xlim(np.min(x) - padding_x, np.max(x) + padding_x)
    ax.set_ylim(np.min(y) - padding_y, np.max(y) + padding_y)
    
    ax.legend()
    plt.show()

def main():
    """
    Main execution loop with a menu to select circuit type.
    """
    while True:
        print("\n" + "#"*40)
        print("--- Transfer Function Analyzer ---")
        print("Please select an option:")
        print("  1. RL Circuit")
        print("  2. RLC Circuit")
        print("  3. 3rd Order System")
        print("  4. 4th Order System")
        print("  q. Quit")
        
        choice = input("Enter your choice (1, 2, 3, 4, or q): ").strip().lower()
        
        coeffs = []
        
        if choice == '1':
            R, L = get_rl_params()
            # H(s) = 1 / (Ls + R)
            coeffs = [L, R]
            
        elif choice == '2':
            R, L, C = get_rlc_params()
            # H(s) = 1 / (LCs^2 + RCs + 1)
            coeffs = [L*C, R*C, 1]
            
        elif choice == '3':
            coeffs = get_coefficients(3)
            
        elif choice == '4':
            coeffs = get_coefficients(4)
            
        elif choice == 'q':
            print("Exiting. Goodbye!")
            break
            
        else:
            print("Invalid choice. Please try again.")
            continue

        # --- Analysis part ---
        if coeffs: # Only proceed if coefficients were set
            # 1. Format Transfer Function
            tf_string = format_tf(coeffs)
            print("\n" + "="*30)
            print("Transfer Function:")
            print(tf_string)
            
            # 2. Find Poles
            poles = find_poles(coeffs)
            print("\nCalculated Poles:")
            if poles.size == 0:
                print("  No poles found.")
            for p in poles:
                # Format as a complex number
                print(f"  {p:.4f}")
            print("="*30 + "\n")

            # 3. Plot Poles
            if poles.size > 0:
                print("Generating pole-zero plot...")
                plot_poles(poles)
            else:
                print("Skipping plot: No poles to display.")
        
        # The plot window blocks the script. 
        # After closing the plot, the loop continues.
        print("\nReturning to main menu...")

if __name__ == "__main__":
    main()

