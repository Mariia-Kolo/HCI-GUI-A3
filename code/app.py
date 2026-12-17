from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QHBoxLayout, QPushButton, QVBoxLayout,QGraphicsOpacityEffect, QSpinBox
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import  QPixmap

import sys

from game_logic import Game21

class SidePanelWidget(QWidget):
    """left side panel with stats at the top and money/betting at the bottom"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidePanel")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        layout = QVBoxLayout(self)

        # Stats section (top)
        statsTitle = QLabel("Statistics")
        statsTitle.setObjectName("panelTitle")
        self.winsLabel = QLabel("Wins: 0")
        self.lossesLabel = QLabel("Losses: 0")
        self.tiesLabel = QLabel("Ties: 0")

        layout.addWidget(statsTitle)
        layout.addWidget(self.winsLabel)
        layout.addWidget(self.lossesLabel)
        layout.addWidget(self.tiesLabel)

        # Push money section to the bottom of the panel
        layout.addStretch(1)

        # Money & betting section (bottom)
        moneyTitle = QLabel("Money & Betting")
        moneyTitle.setObjectName("panelTitle")
        self.initialMoneyLabel = QLabel("Initial: 1000")
        self.currentMoneyLabel = QLabel("Current: 1000")
        self.currentBetLabel = QLabel("Current Bet: 100")

        betInputLabel = QLabel("Set Bet (min 100):")
        self.betSpinBox = QSpinBox()
        self.betSpinBox.setObjectName("betSpinBox")
        self.betSpinBox.setRange(100, 1000)
        self.betSpinBox.setSingleStep(100)
        self.betSpinBox.setValue(100)

        self.restartGameButton = QPushButton("Restart Game")
        self.restartGameButton.setObjectName("restartGameButton")

        layout.addWidget(moneyTitle)
        layout.addWidget(self.initialMoneyLabel)
        layout.addWidget(self.currentMoneyLabel)
        layout.addWidget(self.currentBetLabel)
        layout.addWidget(betInputLabel)
        layout.addWidget(self.betSpinBox)
        layout.addSpacing(10)
        layout.addWidget(self.restartGameButton)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of 21")

        # set the windows dimensions
        self.setGeometry(200, 200, 820, 560)

        self.game = Game21()

        self.initUI()

    def initUI(self):
        # outer layout: left panel + main game area
        outerLayout = QHBoxLayout()
        centralMainWidget = QWidget()
        centralMainWidget.setObjectName("centralMainWidget")
        centralMainWidget.setLayout(outerLayout)
        self.setCentralWidget(centralMainWidget)

        # left side panel (stats on top, money on bottom)
        self.sidePanel = SidePanelWidget(self)
        self.sidePanel.betSpinBox.valueChanged.connect(self.on_bet_changed)
        self.sidePanel.restartGameButton.clicked.connect(self.on_restart_game)
        outerLayout.addWidget(self.sidePanel)

        # main game vertical layout on the right
        mainLayout = QVBoxLayout()
        outerLayout.addLayout(mainLayout, stretch=1)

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

        #Shortcuts
        self.hitButton.setShortcut("ctrl+h")
        self.standButton.setShortcut("ctrl+s")
        self.newRoundButton.setShortcut("ctrl+n")

        #Feedback - displays messages and results 
        self.feedbackLabel = QLabel("Your turn")
        self.feedbackLabel.setObjectName("feedbackLabel")#Style fedback Label
        self.feedbackLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        #Add widgets to main layout      
        #Dealer label, cards and total score label
        mainLayout.addWidget(dealerLabel)
        mainLayout.addLayout(self.dealerCardsLayout)
        mainLayout.addWidget(self.dealerTotalScoreLabel)

        mainLayout.addSpacing(35)


        #Player label, cards and total score label
        mainLayout.addWidget(playerLabel)
        mainLayout.addLayout(self.playerCardsLayout)
        mainLayout.addWidget(self.playerTotalScoreLabel)

        mainLayout.addSpacing(15)

        #feedback label
        mainLayout.addWidget(self.feedbackLabel)
        #adding horizontal layout with buttons
        mainLayout.addLayout(buttonsLayout)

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

    #let the user define bet 
    def on_bet_changed(self, value):
        if self.game.round_state == self.game.PLAYER_TURN:
            self.game.set_bet(value)
            self.update_money_display()
    


     #New Round - start new round and setup new one 
    def on_new_round(self):
        bet = self.sidePanel.betSpinBox.value()
        if not self.game.place_bet_and_start_round(bet):
            self.show_feedback("Not enough money! Reset to play.")
            return
        self.new_round_setup() #new round setup 

    def on_restart_game(self):
        self.game.reset_game_state()
        self.sidePanel.betSpinBox.setEnabled(True)
        self.sidePanel.betSpinBox.setMaximum(max(self.game.min_bet, self.game.balance))
        self.sidePanel.betSpinBox.setValue(self.game.min_bet)
        self.new_round_setup()
        self.show_feedback("Game restarted. Your turn")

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

    #keep record of stats after new round started 
    def update_stats_display(self):
        stats = self.game.get_stats_summary()
        self.sidePanel.winsLabel.setText(f"Wins: {stats['wins']}")
        self.sidePanel.lossesLabel.setText(f"Losses: {stats['losses']}")
        self.sidePanel.tiesLabel.setText(f"Ties: {stats['ties']}")

    #keep money and bets relecvant each round
    def update_money_display(self):
        money = self.game.get_money_summary()
        self.sidePanel.initialMoneyLabel.setText(f"Initial: {money['initial']}")
        self.sidePanel.currentMoneyLabel.setText(f"Current: {money['current']}")
        self.sidePanel.currentBetLabel.setText(f"Current Bet: {money['bet']}")

        if money["current"] >= self.game.min_bet:
            self.sidePanel.betSpinBox.setEnabled(True)
            self.sidePanel.betSpinBox.setMaximum(money["current"])
        else:
            self.sidePanel.betSpinBox.setEnabled(False)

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
        can_play = self.game.balance >= self.game.min_bet
        self.hitButton.setEnabled(True)
        self.standButton.setEnabled(True)

    def end_round(self):
        #disable hit and stand buttons after end of round
        self.hitButton.setEnabled(False)
        self.standButton.setEnabled(False)

         #display game result after end 
        self.show_feedback(self.game.round_result)#Changed from setText to call method show_feedback 

        #display final stats 
        self.update_stats_display()
        self.update_money_display()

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
    try:
        with open("assets/style.qss", "r") as f:
            app.setStyleSheet(f.read()) 
    except FileNotFoundError:
        pass
    # macOS only fix for icons appearing
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
