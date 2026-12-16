from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QHBoxLayout, QPushButton, QVBoxLayout,QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import  QPixmap

import sys

from game_logic import Game21


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of 21")

        # set the windows dimensions
        self.setGeometry(200, 200, 400, 400)

        self.game = Game21()

        self.initUI()

    def initUI(self):
        #creating and arranging all the widgets and layout
        mainLayout = QVBoxLayout() #main vertical layout

        centralMainWidget = QWidget() #main widget to hold all the widgets
        centralMainWidget.setObjectName("centralMainWidget")# Allows styling 
        centralMainWidget.setLayout(mainLayout) #set layout for main widget
        self.setCentralWidget(centralMainWidget) #add main widget to window
        
        #Dealer Section with cards
        self.dealerCardsLayout = QHBoxLayout() #horizontal layout for dealers cards section
        dealerLabel =  QLabel("Dealer") #label of section
        dealerLabel.setObjectName("sectionTitle")

        self.dealerTotalScoreLabel  = QLabel("Dealer Total: 0") #display dealer score
        self.dealerTotalScoreLabel.setObjectName("totalLabel")

        #Player Section with cards
        self.playerCardsLayout = QHBoxLayout() #horizontal layout for players cards section
        playerLabel = QLabel("Player") #label of section
        playerLabel.setObjectName("sectionTitle")
        self.playerTotalScoreLabel = QLabel("Player Total: 0") #display player score
        self.playerTotalScoreLabel.setObjectName("totalLabel")

        #Buttons for hit, stand, new round
        buttonsLayout = QHBoxLayout() #horizontal layout for buttons
        self.hitButton = QPushButton("Hit") #take another card
        self.standButton = QPushButton("Stand") #button to finish turn
        self.newRoundButton = QPushButton("New Round") #start new round

        # Styling
        self.hitButton.setObjectName("hitButton")
        self.standButton.setObjectName("standButton")
        self.newRoundButton.setObjectName("newRoundButton")

        #add button widgets to horizontal layout
        buttonsLayout.addWidget(self.hitButton) #Hit
        buttonsLayout.addWidget(self.standButton) #stand
        buttonsLayout.addWidget(self.newRoundButton) #New Round

        #сonnecting buttons to their methods 
        self.hitButton.clicked.connect(self.on_hit) #Hit
        self.standButton.clicked.connect(self.on_stand) #stand
        self.newRoundButton.clicked.connect(self.on_new_round) #New Round

        #Feedback - displays messages and results 
        self.feedbackLabel = QLabel("Your turn")
        self.feedbackLabel.setObjectName("feedbackLabel")#Style fedback Label

        #Add widgets to main layout      
        #Dealer label, cards and total score label
        mainLayout.addWidget(dealerLabel)
        mainLayout.addLayout(self.dealerCardsLayout)
        mainLayout.addWidget(self.dealerTotalScoreLabel)

        #Player label, cards and total score label
        mainLayout.addWidget(playerLabel)
        mainLayout.addLayout(self.playerCardsLayout)
        mainLayout.addWidget(self.playerTotalScoreLabel)

        #adding horizontal layout with buttons
        mainLayout.addLayout(buttonsLayout)
        #feedback label
        mainLayout.addWidget(self.feedbackLabel)


        #prepare new layout for round
        self.new_round_setup()

        self.feedbackLabel.setObjectName("feedbackLabel")#Styles banner
        self.feedbackLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)#Align the message to center



    # BUTTON ACTIONS

    #Hit method - takes another card and updates the score
    def on_hit(self):
        # Player takes a card
        card = self.game.player_hit()
        #check if player actually received card 
        if card is None:
           return

        self.add_card(self.playerCardsLayout, card) #add card to player 
            #Update player total score after new card
        self.playerTotalScoreLabel.setText(f"Player Total: {self.game.player_total()}")

        #if player goes over 21 score
        if self.game.player_total() > 21:
           self.update_dealer_cards(full=True)#display all dealer cards 
           self.end_round() #end round

      #Stand - ends players turn and reveals dealers cards 
    def on_stand(self):
        if self.game.player_stand():
            self.update_dealer_cards(full=True) #display all dealer cards 
            self.end_round()

     #New Round - start new round and setup new one 
    def on_new_round(self):
        self.game.new_round() #start new round 
        self.new_round_setup() #new round setup 

    # HELPER METHODS

       #Clear layout
    def clear_layout(self, layout):
        # Remove all widgets from a layout
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        #Add card
    def add_card(self, layout, card_text):
        # Create a QLabel showing the card value and add it to the chosen layout.
        label = QLabel(card_text)
        label.setProperty("card", True)#Marks the label as a card for the stylesheet
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)#Centres text
        if card_text=="??":
            label.setProperty("faceDown", True)#hidden 
            pixmap=QPixmap("assets/images/Cardback.jpg")#Reference image: https://www.pinterest.com/designolohic/playing-card-back-designs/
        else:
            pixmap= QPixmap(card_file(card_text))

        if pixmap.isNull(): #Handle a missing image 
            print("Missing image for card:", card_text)
            label.setProperty("cardFallback", True)#CSS styling
            label.setFixedSize(72, 100)#fixed size for card
        else:
            label.setPixmap(pixmap.scaledToWidth(72))#All cards remain the same size
        layout.addWidget(label)
        self.fade_in(label)#calls method to perform transition when a card is added

      #Update dealer cards
    def update_dealer_cards(self, full=False):
        # Show dealer cards; hide the first card until revealed
        self.clear_layout(self.dealerCardsLayout)

        for i, card in enumerate(self.game.dealer_hand):#Loops over the dealer cards 
            if i == 0 and not full:#If it is the dealers first card and teh round is not over
                self.add_card(self.dealerCardsLayout,"??")#add face-down card to dealers row
            else:
                self.add_card(self.dealerCardsLayout, card)#shows the visible cards

        #update dealer total score label
        self.dealerTotalScoreLabel.setText(f"Dealer Total: {self.game.dealer_total()}")

    def new_round_setup(self):
        #clear player cards from previous round
        self.clear_layout(self.playerCardsLayout)

        #update player total score and feedback
        self.playerTotalScoreLabel.setText(f"Player Total: {self.game.player_total()}")
        self.show_feedback("Your turn")#Call method show_feedback

        #update dealer cards
        self.update_dealer_cards()
  
         #add each of players card to player layout 
        for card in self.game.player_hand:
            self.add_card(self.playerCardsLayout, card)

        #enable hit and stand buttons
        self.hitButton.setEnabled(True)
        self.standButton.setEnabled(True)

        #ShortCuts
        self.hitButton.setShortcut("ctrl + H")#Hit button shortcut
        self.standButton.setShortcut("ctrl + S")#Stand button shortcut
        self.newRoundButton.setShortcut("ctrl + N")#new Round button shortcut
        

    def end_round(self):
        #disable hit and stand buttons after end of round
        self.hitButton.setEnabled(False)
        self.standButton.setEnabled(False)

         #display game result after end 
        self.show_feedback(self.game.round_result)#Changed from setText to call method show_feedback 


    def show_feedback(self,message):#Allows different messages to display based on the result
        if("Player wins" in message):#Player Win Design
            self.feedbackLabel.setText(f"✔ {message}")
            self.feedbackLabel.setStyleSheet("background-color: #FFC857; color: #0B1F3A; border: 3px solid #FFF8F0;")
        elif "Dealer wins" in message:#Dealer win design
            self.feedbackLabel.setText(f"✖ {message}")
            self.feedbackLabel.setStyleSheet("background-color: #B3261E; color: #FFFFFF; border: 3px solid #FFFFFF;")
        elif "Push" in message:#Tie design
            self.feedbackLabel.setText(f"= {message}")
            self.feedbackLabel.setStyleSheet("background-color: #9DB0C9; color: #0B1F3A; border: 3px dashed #FFF8F0;")
        else:#Players turn
            self.feedbackLabel.setText(message)
            self.feedbackLabel.setStyleSheet("background-color: #FFF8F0; color: #0B1F3A; border: 2px solid #FFF8F0;")

    def fade_in(self, widget):#Takes any widget and fades it in
            effect = QGraphicsOpacityEffect(widget)#Creates an opacity effect
            widget.setGraphicsEffect(effect)#Applies the effect to the card
            anim = QPropertyAnimation(effect, b"opacity", widget)#Creates the animation
            anim.setDuration(400)#animation time
            anim.setStartValue(0.0)#Opcaity goes from 0 (Invisible)
            anim.setEndValue(1.0) #Opcaity goes from 1 (Visible)
            anim.setEasingCurve(QEasingCurve.Type.InOutCubic)#Makes the fade start slowly and speed up and slow down at the end
            anim.start()#Runs the animation
            
def suit_name(symbol):#Turns a symbol into the words used for the images
        if symbol == "♠":
            return "spades"
        elif symbol == "♥":
            return "hearts"
        elif symbol == "♦":
            return "diamonds"
        else:
            return "clubs"

def card_file(card_text):#Turns the card String to the image file path
        rank = card_text[:-1]#Removes the suit symbol
        suit = suit_name(card_text[-1])#gets the last character (suit symbol)
        return "assets/images/card_" + suit + "_" + rank + ".png"#Naming pattern for all the 52 decks Image Reference: https://github.com/AustinGabriel/Public-Domain-and-CC0-Playing-Cards/tree/main

    

if __name__ == '__main__':
    app = QApplication(sys.argv)
    with open("assets/style.qss", "r") as f:
        app.setStyleSheet(f.read()) 
    # macOS only fix for icons appearing
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
