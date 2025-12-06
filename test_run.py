"""Test script to verify the model runs correctly"""
import sys
import traceback

try:
    print("=" * 60)
    print("Testing model execution...")
    print("=" * 60)
    sys.stdout.flush()
    
    import main
    print("\n✓ Model imported successfully")
    sys.stdout.flush()
    
    print("\nRunning main function...")
    sys.stdout.flush()
    
    df, future_df, model_fossil, model_renewable = main.main()
    
    print("\n" + "=" * 60)
    print("✓ Model executed successfully!")
    print("=" * 60)
    print(f"\nHistorical data shape: {df.shape}")
    print(f"Future predictions shape: {future_df.shape}")
    sys.stdout.flush()
    
except Exception as e:
    print(f"\n✗ Error occurred: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)

