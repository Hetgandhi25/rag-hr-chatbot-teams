from pyngrok import ngrok
import time
 
# Start the tunnel on port 3978
print("\ni am called by azure------1")
public_url = ngrok.connect(3978).public_url
 #print("\ni am called by azure------2")
print("\n=================================================")

print(f"COPY THIS URL: {public_url}")
 print("\ni am called by azure------3") 
print("=================================================\n")
 
# Keep the script running forever so the tunnel stays open

try:

    while True:

        time.sleep(1)

except KeyboardInterrupt:

    print("Tunnel closed.")
 