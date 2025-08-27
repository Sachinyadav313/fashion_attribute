import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def create_visualizations(csv_file_path):
    
    try:
        df = pd.read_csv(csv_file_path)
    except FileNotFoundError:
        print(f"Error: The file '{csv_file_path}' was not found.")
        print("Please make sure you have run the main.py script successfully first.")
        return

    print("Generating visualizations from the output data...")

    # Set a nice style for the plots
    sns.set_theme(style="whitegrid")

    # List of attributes to plot
    attributes_to_plot = ['neckline', 'silhouette', 'waistline', 'sleeves']

    for attribute in attributes_to_plot:
        # Create a figure
        plt.figure(figsize=(12, 8))
        
        # Create the count plot
        sns.countplot(y=attribute, data=df, order=df[attribute].value_counts().index, palette='viridis')
        
        # Add titles and labels
        plt.title(f'Distribution of {attribute.capitalize()} Styles', fontsize=16)
        plt.xlabel('Count', fontsize=12)
        plt.ylabel(attribute.capitalize(), fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout() # Adjust layout to make room for labels
        
        # Save the plot to a file
        output_filename = f'{attribute}_distribution.png'
        plt.savefig(output_filename)
        print(f"-> Saved chart to {output_filename}")

    plt.show()


if __name__ == "__main__":
    # The name of the file created by your main script
    CSV_FILE = "gemini_fashion_attributes.csv"
    create_visualizations(CSV_FILE)