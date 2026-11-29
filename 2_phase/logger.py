import pandas as pd
    
class Logger:
    def __init__(self, log_file):
        self.log_file = log_file
        self.data = pd.DataFrame(columns=['timestamp', 'message'])

    def log(self, message):
        timestamp = pd.Timestamp.now()
        new_entry = pd.DataFrame({'timestamp': [timestamp], 'message': [message]})
        self.data = pd.concat([self.data, new_entry], ignore_index=True)
        self.data.to_csv(self.log_file, index=False)

    def get_logs(self):
        return self.data