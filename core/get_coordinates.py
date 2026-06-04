import cv2

# Store the points you click
points = []

def click_event(event, x, y, flags, params):
    # When you left-click the mouse, save the X/Y coordinates
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append([x, y])
        
        # Draw a red dot where you clicked so you can see it
        cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)
        cv2.imshow('Click 4 corners of the zone', frame)
        print(f"Point recorded: [{x}, {y}]")

# 1. Open the video file
cap = cv2.VideoCapture('../data/Store 2/billing_area.mp4')
success, frame = cap.read()
cap.release()

if not success:
    print("[ERROR] Could not read video. Check the path!")
    exit()

print("=========================================")
print("INSTRUCTIONS:")
print("1. A window will open showing the first frame of your video.")
print("2. CLICK on the screen 4 times to draw the corners of the Billing Zone.")
print("3. Press 'q' on your keyboard when finished.")
print("=========================================\n")

cv2.imshow('Click 4 corners of the zone', frame)
cv2.setMouseCallback('Click 4 corners of the zone', click_event)

# Wait for the user to press 'q'
while True:
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()

# Print the final array for you to copy
print("\n=== COPY AND PASTE THIS INTO YOUR vision_pipeline.py ===")
print(f"np.array({points}, np.int32)")
print("========================================================\n")