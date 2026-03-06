########################
# HOW TO READ THE TEST #
######################## 

'''
nb_items nb_constraints optimal_value
value_of_each_item  ...  ...  ...
weights_of_each_item  ...  ...  ... (constraint number 1)
...
...
...
weights_of_each_item  ...  ...  ... (constraint number n, with n = nb_constraints)
bag_capacity (corresponding to constraints number 1)
...
...
...
bag_capacity_constraint_1 ... ... ... ... bag_capacity_constraint_n (always last line)
'''

#for the test chosen, with X being the number chosen, the name is thus   testX_constraintX

#####################
# THE ORIGINAL FILE #
#####################

7 #there are 7 tests
  #test 1
 6 10 3800
 100 600 1200 2400 500 2000 #values
 8 12 13 64 22 41 #constraint 1
 8 12 13 75 22 41
 3 6 4 18 6 4
 5 10 8 32 6 12
 5 13 8 42 6 20
 5 13 8 48 6 20
 0 0 0 0 8 0
 3 0 4 0 8 0
 3 2 4 0 8 4
 3 2 4 8 8 4 #constraint 10
 80 96 20 36 44 48 10 18 22 24 # limit for constraint 1 .... ..... .... limit for constraint 10
 
 10 10 8706.1
 600.1 310.5 1800 3850 18.6 198.7 882 4200 402.5 327
 20 5 100 200 2 4 60 150 80 40
 20 7 130 280 2 8 110 210 100 40
 60 3 50 100 4 2 20 40 6 12
 60 8 70 200 4 6 40 70 16 20
 60 13 70 250 4 10 60 90 20 24
 60 13 70 280 4 10 70 105 22 28
 5 2 20 100 2 5 10 60 0 0
 45 14 80 180 6 10 40 100 20 0
 55 14 80 200 6 10 50 140 30 40
 65 14 80 220 6 10 50 180 30 50
 450 540 200 360 440 480 200 360 440 480
 
 15 10 4015
 100 220 90 400 300 400 205 120 160 580 400 140 100 1300 650
 8 24 13 80 70 80 45 15 28 90 130 32 20 120 40
 8 44 13 100 100 90 75 25 28 120 130 32 40 160 40
 3 6 4 20 20 30 8 3 12 14 40 6 3 20 5
 5 9 6 40 30 40 16 5 18 24 60 16 11 30 25
 5 11 7 50 40 40 19 7 18 29 70 21 17 30 25
 5 11 7 55 40 40 21 9 18 29 70 21 17 35 25
 0 0 1 10 4 10 0 6 0 6 32 3 0 70 10
 3 4 5 20 14 20 6 12 10 18 42 9 12 100 20
 3 6 9 30 29 20 12 12 10 30 42 18 18 110 20
 3 8 9 35 29 20 16 15 10 30 42 20 18 120 20
 550 700 130 240 280 310 110 205 260 275
 
 20 10 6120
 100 220 90 400 300 400 205 120 160 580 400 140 100 1300 650
 320 480 80 60 2550
 8 24 13 80 70 80 45 15 28 90 130 32 20 120 40
 30 20 6 3 180
 8 44 13 100 100 90 75 25 28 120 130 32 40 160 40
 60 55 10 6 240
 3 6 4 20 20 30 8 3 12 14 40 6 3 20 5
 0 5 3 0 20
 5 9 6 40 30 40 16 5 18 24 60 16 11 30 25
 10 13 5 1 80
 5 11 7 50 40 40 19 7 18 29 70 21 17 30 25
 15 25 5 1 100
 5 11 7 55 40 40 21 9 18 29 70 21 17 35 25
 20 25 5 2 110
 0 0 1 10 4 10 0 6 0 6 32 3 0 70 10
 0 0 0 0 0
 3 4 5 20 14 20 6 12 10 18 42 9 12 100 20
 5 6 4 1 20
 3 6 9 30 29 20 12 12 10 30 42 18 18 110 20
 15 18 7 2 40
 3 8 9 35 29 20 16 15 10 30 42 20 18 120 20
 20 22 7 3 50
 550 700 130 240 280 310 110 205 260 275
 
 28 10 12400
 100 220 90 400 300 400 205 120 160 580 400 140 100 1300 650
 320 480 80 60 2550 3100 1100 950 450 300 220 200 520
 8 24 13 80 70 80 45 15 28 90 130 32 20 120 40
 30 20 6 3 180 220 50 30 50 12 5 8 18
 8 44 13 100 100 90 75 25 28 120 130 32 40 160 40
 60 55 10 6 240 290 80 90 70 27 17 8 28
 3 6 4 20 20 30 8 3 12 14 40 6 3 20 5
 0 5 3 0 20 30 40 10 0 5 0 0 10
 5 9 6 40 30 40 16 5 18 24 60 16 11 30 25
 10 13 5 1 80 60 50 20 30 10 5 3 20
 5 11 7 50 40 40 19 7 18 29 70 21 17 30 25
 15 25 5 1 100 70 55 20 50 15 15 6 20
 5 11 7 55 40 40 21 9 18 29 70 21 17 35 25
 20 25 5 2 110 70 55 20 50 20 15 6 20
 0 0 1 10 4 10 0 6 0 6 32 3 0 70 10
 0 0 0 0 0 30 10 0 10 10 5 0 10
 3 4 5 20 14 20 6 12 10 18 42 9 12 100 20
 5 6 4 1 20 50 30 5 20 20 10 10 20
 3 6 9 30 29 20 12 12 10 30 42 18 18 110 20
 15 18 7 2 40 60 50 25 25 25 15 10 28
 3 8 9 35 29 20 16 15 10 30 42 20 18 120 20
 20 22 7 3 50 60 55 25 30 25 15 10 28
 930 1210 272 462 532 572 240 400 470 490
 
 39 5 10618
 560 1125 300 620 2100 431 68 328 47 122 322 196 41 25 425 4260
 416 115 82 22 631 132 420 86 42 103 215 81 91 26 49 420
 316 72 71 49 108 116 90
 40 91 10 30 160 20 3 12 3 18 9 25 1 1 10 280 10 8 1 1 49 8 21
 6 1
 5 10 8 2 1 0 10 42 6 4 8 0 10 1
 16 92 41 16 150 23 4 18 6 0 12 8 2 1 0 200 20 6 2 1 70 9 22 4
 1 5
 10 6 4 0 4 12 8 4 3 0 10 0 6
 38 39 32 71 80 26 5 40 8 12 30 15 0 1 23 100 0 20 3 0 40 6 8 0
 6 4
 22 4 6 1 5 14 8 2 8 0 20 0 0
 8 71 30 60 200 18 6 30 4 8 31 6 3 0 18 60 21 4 0 2 32 15 31 2
 2 7
 8 2 8 0 2 8 6 7 1 0 0 20 8
 38 52 30 42 170 9 7 20 0 3 21 4 1 2 14 310 8 4 6 1 18 15 38 10
 4 8
 6 0 0 3 0 10 6 1 3 0 3 5 4
 600 500 500 500 600
 
 50 5 16537
 560 1125 300 620 2100 431 68 328 47 122 322 196 41 25 425 4260
 416 115 82 22 631 132 420 86 42 103 215 81 91 26 49 420
 316 72 71 49 108 116 90 738 1811 430 3060 215 58 296 620 418
 47 81
 40 91 10 30 160 20 3 12 3 18 9 25 1 1 10 280 10 8 1 1 49 8 21
 6 1
 5 10 8 2 1 0 10 42 6 4 8 0 10 1 40 86 11 120 8 3 32 28 13 2 4
 16 92 41 16 150 23 4 18 6 0 12 8 2 1 0 200 20 6 2 1 70 9 22 4
 1 5
 10 6 4 0 4 12 8 4 3 0 10 0 6 28 93 9 30 22 0 36 45 13 2 2
 38 39 32 71 80 26 5 40 8 12 30 15 0 1 23 100 0 20 3 0 40 6 8 0
 6 4
 22 4 6 1 5 14 8 2 8 0 20 0 0 6 12 6 80 13 6 22 14 0 1 2
 8 71 30 60 200 18 6 30 4 8 31 6 3 0 18 60 21 4 0 2 32 15 31 2
 2 7
 8 2 8 0 2 8 6 7 1 0 0 20 8 14 20 2 40 6 1 14 20 12 0 1
 38 52 30 42 170 9 7 20 0 3 21 4 1 2 14 310 8 4 6 1 18 15 38 10
 4 8
 6 0 0 3 0 10 6 1 3 0 3 5 4 0 30 12 16 18 3 16 22 30 4 0
 800 650 550 550 650

 ##############################
 # WHY DID WE CHOSE SOME TEST #
 ############################## 
 
 Problème 1 (n=6, m=10)
• Contrainte 2 (b=96, poids = [8,12,13,75,22,41]):
	◦ Profil: capacité large avec un item très lourd (x4=75).
	◦ Intérêt: teste la myopie des greedy ratio/valeur/poids face à un “éléphant” rentable; BnB/DP devraient trancher proprement.
• Contrainte 3 (b=20, poids = [3,6,4,18,6,4]):
	◦ Profil: serrée, poids modestes et variés.
	◦ Intérêt: cas “tight” qui met en valeur le tri par ratio et l’exactitude DP/BnB; bon stress test pour greedy value/weight.
• Contrainte 10 (b=24, poids = [3,2,4,8,8,4]):
	◦ Profil: médian, sans zéros, avec quelques poids égaux.
	◦ Intérêt: réduit les effets de cas triviaux; utile pour comparer les heuristiques de tri sur des poids proches.
Problème 3 (n=15, m=10)
• Contrainte 3 (b=130, poids variés bas/moyens):
	◦ Profil: serrée, beaucoup de petits poids; grande combinatoire.
	◦ Intérêt: met à l’épreuve greedy ratio et DP FPTAS; BnB DFS peut souffrir sans bon ordre; PQ aide.
• Contrainte 8 (b=205, poids avec un “gros” à 100):
	◦ Profil: médiane avec un outlier significatif.
	◦ Intérêt: observe si les greedy ratio évitent le gros piège; BnB/PQ doivent gérer la structure; DP reste solide.
• Contrainte 2 (b=700, poids élevés sur certains items):
	◦ Profil: large, plusieurs items lourds.
	◦ Intérêt: voir comment les heuristiques remplissent beaucoup et si la sélection se rapproche des exactes; FPTAS devrait être proche optimal.
Problème 6 (n=39, m=5)
• Contrainte 2 (b=500):
	◦ Profil: distribution des poids hétérogène avec zéros épars.
	◦ Intérêt: bon discriminant pour greedy ratio; BnB avec PQ gagne fortement vs DFS; brute force impraticable, DP dépend de capacité.
• Contrainte 1 (b=600):
	◦ Profil: plus large; plus de latitude.
	◦ Intérêt: compare les gains des heuristiques quand la capacité augmente; FPTAS vs DP bottom-up/top-down.
• Contrainte 4 (b=500):
	◦ Profil: structure de poids différente à capacité égale.
	◦ Intérêt: permet une comparaison “à capacité constante”: met en évidence la sensibilité aux profils de poids.


