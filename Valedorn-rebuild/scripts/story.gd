class_name Story
## The words of the game, from STORY.md. Tales are pictures with a line beneath; talks are spoken in the world.

# picture, dead realm?, where to look (0..1 across, 0..1 down), figures [sheet, frame, x, flip, tint], words
const TALES := {
	prologue = [
		["wheat", true, Vector2(0.0, 0.7), [["elara", 0, 196, true, Color.WHITE], ["caelen", 0, 128, false, Color.WHITE]], "Three hundred years ago Valedorn was golden. Caelen kept its walls. He loved Elara."],
		["ward", false, Vector2(0.3, 0.8), [["doctor", 0, 214, false, Color(0.6, 0.6, 0.6)], ["elara", 15, 120, false, Color(0.8, 0.85, 0.8)]], "Then the plague came. He gave everything he had to save her. It was not enough."],
		["bridge", false, Vector2(0.5, 0.9), [["caelen", 15, 150, false, Color(0.85, 0.75, 0.75)]], "He buried her. He laid down his oath to the guard, and went looking for what no one should find."],
		["vault", true, Vector2(0.5, 0.6), [["vaelith", 0, 206, false, Color.WHITE], ["caelen", 15, 104, false, Color(0.7, 0.75, 0.8)]], "Between life and death he found Vaelith, the Mother of Mourning, in chains. \"She may live,\" she said. \"Death will take a life in return.\""],
		["nave", false, Vector2(0.4, 0.8), [["elara", 0, 176, false, Color.WHITE], ["caelen", 8, 128, false, Color(0.55, 0.5, 0.55)]], "Elara opened her eyes. Caelen died in her arms."],
		["tree", true, Vector2(0.5, 0.7), [["caelen", 0, 92, false, Color(1, 0.9, 0.85)], ["elara", 0, 228, true, Color(0.75, 0.95, 1.1)]], "Two souls, one life. When one walks among the living, the other walks among the dead. They can never stand side by side again."],
		["nave", false, Vector2(0.4, 0.8), [["caelen", 0, 160, false, Color.WHITE]], "Three hundred years later, he wakes. Four Horsemen hold four seals. Break them, the old words say, and the curse breaks too."]],
	doctor = [
		["ward", true, Vector2(0.4, 0.8), [["elara", 0, 150, false, Color.WHITE]], "The first fragment is cold. Elara knows this sickness. It never spread like a plague. It went from door to door, as if it had been sent."],
		["vault", true, Vector2(0.5, 0.6), [["vaelith", 0, 176, false, Color(0.35, 0.35, 0.45)]], "Somewhere below, a chain falls slack."]],
	general = [
		["keep", false, Vector2(0.4, 0.8), [["caelen", 15, 150, false, Color.WHITE]], "The second fragment. Caelen knew the armour. He knew the voice. The war had been waiting for the guard who walked away."],
		["vault", true, Vector2(0.5, 0.6), [["vaelith", 0, 176, false, Color(0.55, 0.55, 0.65)]], "A second chain. In the dark, someone hums a lullaby."]],
	famine = [
		["wheat", true, Vector2(0.0, 0.7), [["elara", 0, 128, false, Color.WHITE]], "The third fragment. For one breath the fields stand gold again, the way the dead remember them. No one is left to bring them in."],
		["vault", true, Vector2(0.5, 0.6), [["vaelith", 0, 176, false, Color(0.85, 0.85, 0.95)]], "\"You are so close now,\" says the Mother of Mourning. \"One more, my dears. Only one.\""]],
	death = [
		["silence", true, Vector2(0.5, 0.75), [["elara", 0, 176, false, Color.WHITE]], "The fourth fragment weighs nothing at all. He puts it into her hands himself. \"I would have come for you gently,\" says Death. \"Both of you. On the same night.\""],
		["vault", false, Vector2(0.5, 0.6), [], "Caelen lays the four pieces side by side. They were never made to break a curse. Put together, they have the shape of a lock."],
		["vault", true, Vector2(0.5, 0.6), [["vaelith", 0, 176, false, Color.WHITE]], "The last chain falls. \"Three hundred years,\" says the Mother of Mourning, and she steps out over the broken seal. \"Thank you, my dears.\""]],
	mother = [
		["cradle_empty", false, Vector2(0.55, 0.12), [["vaelith", 0, 176, false, Color.WHITE]], "The wheel stops turning. The thread goes out of her hands. She is only someone who was sitting beside a bed, a long time ago, and never got up."],
		["cradle_empty", true, Vector2(0.55, 0.12), [["caelen", 0, 140, false, Color.WHITE], ["elara", 0, 186, true, Color.WHITE]], "\"I know,\" says Elara. \"I know. You can put it down now.\""],
		["cradle_empty", false, Vector2(0.55, 0.12), [], "The cradle stops rocking. There is one life in it, burning very low. It was made for one person. They have been passing it back and forth for three hundred years."]],
	end1 = [
		["cradle_empty", false, Vector2(0.55, 0.12), [["caelen", 15, 140, false, Color.WHITE], ["elara", 0, 190, true, Color.WHITE]], "Caelen closes her hands around it. \"You had it first,\" he says. \"I only ever borrowed it.\""],
		["belltower", false, Vector2(0.4, 0.6), [], "The wall between the realms closes like a healed wound. Bells ring over Valedorn. For the first time in three hundred years they are only telling the hour."],
		["wheat", true, Vector2(0.0, 0.7), [["elara", 0, 150, false, Color.WHITE]], "Elara lives. She plants the last of the seed corn. She grows old, which is a thing she had forgotten people did."],
		["dawn", false, Vector2(0.6, 0.6), [["elara", 0, 150, false, Color.WHITE]], "Every evening she tells him about the day, a little to her left. No one answers. She was never waiting for him to."]],
	end2 = [
		["cradle_empty", true, Vector2(0.55, 0.12), [["elara", 15, 184, true, Color.WHITE], ["caelen", 0, 136, false, Color.WHITE]], "Elara puts it in his hands. \"You gave me yours once without asking,\" she says. \"So now you know what it was like.\""],
		["nave", false, Vector2(0.4, 0.8), [["caelen", 15, 160, false, Color.WHITE]], "He looks for the old words, the ones that open doors. He finds that he remembers every one of them. He does not say them."],
		["rampart", false, Vector2(0.5, 0.6), [["caelen", 0, 120, false, Color.WHITE], ["guard", 0, 206, false, Color(0.8, 0.75, 0.75)]], "Caelen lives. He goes back to the gate he walked away from, and tells the men at the fire that they can go home."],
		["dawn", false, Vector2(0.6, 0.6), [["caelen", 0, 150, false, Color.WHITE]], "He buried her once and called it love that he could not bear it. This time he carries the stone up the hill himself, and cuts both their names, and stays until the sun is up."]],
	end3 = [
		["cradle_empty", false, Vector2(0.55, 0.12), [["caelen", 0, 146, false, Color.WHITE], ["elara", 0, 176, true, Color.WHITE]], "\"No,\" they say, both together, and neither of them lets go."],
		["wheat", false, Vector2(0.0, 0.7), [["pilgrim", 0, 66, false, Color(0.7, 0.65, 0.6)], ["pilgrim", 3, 112, false, Color(0.8, 0.75, 0.7)], ["hushed", 0, 196, true, Color(0.75, 0.7, 0.65)], ["pilgrim", 5, 250, false, Color(0.65, 0.6, 0.55)]], "What is left of the wall comes down. The dead walk up into the fields, and the living go down to meet them, and soon no one can say which is which."],
		["cradle", false, Vector2(0.2, 0.6), [["caelen", 0, 146, false, Color.WHITE], ["elara", 0, 176, true, Color.WHITE]], "Valedorn falls a tower at a time. They do not see it. They are looking at each other."],
		["cradle_empty", false, Vector2(0.55, 0.12), [["elara", 0, 166, false, Color(0.45, 0.4, 0.5)]], "It is quiet now. There is an empty cradle in the dark, and someone has to rock it. She finds that she knows the tune."]],
	end4 = [
		["cradle_empty", true, Vector2(0.55, 0.12), [["caelen", 0, 140, false, Color.WHITE], ["elara", 0, 186, true, Color.WHITE]], "They have kept every memory the dead left behind. A forge left lit. A strap tied with red silk. A voice that only wanted to say goodnight. Every one of them had to let go of someone."],
		["cradle_empty", false, Vector2(0.55, 0.12), [["caelen", 15, 144, false, Color.WHITE], ["elara", 15, 178, true, Color.WHITE]], "\"I don't want to lose you,\" says Caelen. \"You won't,\" says Elara. \"You'll only have to stop holding on.\" They set the life down between them, and open their hands."],
		["cathedral", true, Vector2(0.4, 0.7), [["death", 0, 168, false, Color.WHITE]], "All over Valedorn, the dead lie down. In a quiet hall, someone very tired puts out the last candle, and smiles, and goes to meet them at the door."],
		["dawn", true, Vector2(0.6, 0.6), [["caelen", 0, 132, false, Color.WHITE], ["elara", 0, 164, true, Color.WHITE]], "There is a hill with a tree on it. She had been eating his bread. He had been pretending not to notice. They climb it one more time."],
		["dawn", false, Vector2(0.6, 0.6), [["caelen", 0, 136, false, Color(0.6, 0.85, 1.0, 0.55)], ["elara", 0, 160, true, Color(0.6, 0.85, 1.0, 0.55)]], "\"Look,\" says Elara. \"The sun.\""],
		["dawn", false, Vector2(0.6, 0.6), [], "When it is up there is no one beneath the tree. Only two rings in the grass, lying close enough to touch."]]}

## The four ways it can end: what it is called, what you are choosing, and what is left.
const ENDINGS := [["Until Death", "Caelen gives the life back. Elara keeps it.", "She remains."], ["A Promise Kept", "Elara gives the life back. Caelen keeps it.", "He remains."], ["Eternal Devotion", "Neither of you lets go.", "Nothing else remains."], ["The Last Goodbye", "Set it down, together.", "No one remains. No one is alone."]]

const TALKS := {
	digger = ["The Gravedigger", ["You're the one from the oldest grave. I filled that hole myself. Three hundred years, near enough.", "There were two of you, and one name on the stone. She made me cut it that way.", "Wheat, towers, bells. We had all of it. Now the dead walk up and ask me the hour."]],
	nun = ["A Sister of the Parish", ["Do not be afraid. I am one of the few who remembers how to be sorry.", "The first to fall ill had touched no one. Nor had the second. We prayed over that for a long time.", "A plague has no choices to make. This one chose."]],
	soldier = ["A Soldier at the Fire", ["Caelen? No. Caelen left. He buried a girl and he walked out through that gate.", "We held it for him. We are still holding it. No one ever told us to stop.", "He is inside, what's left of him. He has no head, but he still gives the orders."]],
	miller = ["The Last Miller", ["Look at it with her eyes, once. Then you'll know why we could not leave.", "The King of these fields swore that no one in Valedorn would ever go hungry. So he ate the hunger. All of it.", "He sits down at that table every night. There is never anything on it."]],
	granary = ["A Voice in the Grain", ["We hid the seed corn here. The last of it. We swore we would starve before we ate it.", "And we did.", "Take it, if you can carry it. Somebody should plant something."]],
	verger = ["The Verger", ["(They hold up a slate. The chalk has worn it nearly through.)", "\"We took the vow so He would not hear us. If Death could not hear us, He could not call us.\"", "\"It worked. No one has died in this house for three hundred years. Look at them. Look at what it did.\"", "(They wipe the slate clean, and write one more line.) \"Go down. Be kind to Him. He is so tired.\""]],
	nurse = ["The Nurse", ["She was only a woman. No one ever puts that in the stories.", "There was a little one, and a fever. And after, she would not put the blanket down. That's all. That is the whole of it.", "Every grief in Valedorn, she picks it up and rocks it. She thinks they are all the same one.", "You can't hate her. I have tried. But somebody has to tell her it's morning."]]}

## What they say to each other at a shrine. One speaks, and the other hears it from the far side.
const SHRINES := {
	"First Vow": [["Caelen", "Are you there?"], ["Elara", "Always. A little to your left, I think."]],
	"West Walk": [["Elara", "You used to stand watch on this bridge. I used to bring you bread."], ["Caelen", "You used to eat half of it on the way."]],
	"Sick Ward": [["Elara", "I know this room."], ["Caelen", "Don't look at the beds."], ["Elara", "I have to. They're looking at me."]],
	"Belfry": [["Caelen", "When this is over I want to see your face."], ["Elara", "It's older than you remember. So is yours."]],
	"Watchfire": [["Caelen", "I left them, Elara. All of them."], ["Elara", "You left them for me. I have had three hundred years to be sorry for that."]],
	"Red Keep": [["Caelen", "He was my captain."], ["Elara", "Then let him rest."]],
	"Harvest Road": [["Elara", "It's beautiful here. It's all still gold on my side."], ["Caelen", "Tell me about it. It's all dust on mine."]],
	"Fields of Want": [["Elara", "Each time we change places, something laughs. Do you hear it?"], ["Caelen", "I thought that was the wind."]],
	"The Silent Nave": [["Caelen", "It's quiet."], ["Elara", "Then listen. That's your heart. I had almost forgotten the sound of it."]],
	"The Named Dead": [["Elara", "If it doesn't break the curse. If it's only this, for ever."], ["Caelen", "Then it's this."], ["Elara", "He sounded sorry for us, in my dreams. I never asked him why."]],
	"Where Two Stand": [["Caelen", "Your hand is warm."], ["Elara", "So is yours. That's how I know something is very wrong."]],
	"What She Kept": [["Elara", "Whatever is in there with her, she'll ask us to choose."], ["Caelen", "Then we choose together."], ["Elara", "That's what I'm afraid of. I know what you'd choose."], ["Caelen", "And I know what you would."]]}

## The first words they have said face to face in three hundred years.
const REUNION := [["Elara", "Caelen."], ["Caelen", "Don't move. If you move, you'll be gone."], ["Elara", "I'm not going anywhere. Look. I'm standing right beside you."], ["Caelen", "Three hundred years. I had a whole speech."], ["Elara", "Later. The wall between us is gone, love. It was holding up everything else."]]

## She grows stronger with every exchange, and lets them know it.
const WHISPERS := {1: "Something very old opens its eyes.", 15: "\"Again,\" whispers a voice that is neither of theirs.", 45: "\"Every time you cross, you leave the door a little wider.\"", 100: "\"You could stop,\" says Vaelith kindly. \"But you won't. I never could.\"", 200: "\"I can almost stand.\""}
const GREET := {doctor = "\"I came for the sick. There was no one else left to heal.\"", general = "\"You are late to your post, guardsman.\"", famine = "\"Sit. Eat. There is nothing. There is so much of it.\"", death = "\"I have been patient with you both. Please. Not this one.\"", mother = "\"Hush now. Come here, both of you. Let me hold you. I will never let you go.\""}
