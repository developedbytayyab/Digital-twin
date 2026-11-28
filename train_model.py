from ml_detector import train_model, MODEL_PATH
if __name__ == "__main__":
    train_model()
    print(f"Model trained and saved to: {MODEL_PATH}")
