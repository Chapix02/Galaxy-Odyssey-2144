# Galaxy Odyssey 2144 - version simplifiee
# Menu : gauche/droite = choisir le niveau, Espace = jouer, C = couleur du vaisseau
# Jeu  : fleches gauche/droite (ou Q/D) = changer de voie
# R = rejouer, M = menu, Echap = quitter

import random
import sys
import pygame

pygame.init()

# ---------- constantes
LARGEUR, HAUTEUR = 1200, 800     # fenetre (paysage)
ROUTE = 600                      # largeur de la route
X0 = (LARGEUR - ROUTE) // 2      # la route commence ici (centree)
VOIE = ROUTE // 3                # largeur d'une voie

BLANC = (232, 236, 245)
BLEU = (61, 165, 255)
ORANGE = (255, 106, 43)
VERT = (61, 220, 151)
JAUNE = (255, 215, 64)
COULEURS = [BLEU, VERT, (199, 125, 255), JAUNE]

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Galaxy Odyssey 2144")
clock = pygame.time.Clock()
police = pygame.font.SysFont(None, 30)
grande_police = pygame.font.SysFont(None, 56)

# ---------- les 15 niveaux : [nom, vitesse, longueur, quota par secteur, intervalle obstacles]
niveaux = []
planetes = ["Terre", "Mars", "Lune"]
for p in range(3):
    for n in range(5):
        nom = planetes[p] + " 2144 - Niveau " + str(n + 1)
        vitesse = 300 + p * 60 + n * 15
        longueur = 9000 + n * 1500
        quota = 4 + n + p
        intervalle = 0.9 - p * 0.1 - n * 0.04
        niveaux.append([nom, vitesse, longueur, quota, intervalle])

# ---------- sauvegarde dans un fichier texte : "pieces niveau_debloque couleur"
def charger():
    try:
        fichier = open("sauvegarde.txt", "r")
        a, b, c = fichier.read().split()
        fichier.close()
        return int(a), int(b), int(c)
    except:
        return 0, 0, 0

def sauvegarder():
    fichier = open("sauvegarde.txt", "w")
    fichier.write(str(pieces_totales) + " " + str(debloque) + " " + str(couleur))
    fichier.close()

pieces_totales, debloque, couleur = charger()
choix = debloque          # niveau choisi dans le menu


def centre_voie(voie):
    return X0 + voie * VOIE + VOIE // 2


def ecrire(texte, x, y, coul, p=police):
    image = p.render(texte, True, coul)
    ecran.blit(image, image.get_rect(center=(x, y)))


def nouvelle_partie():
    global voie, x, distance, secteur, pieces_secteur, pieces_partie
    global obstacles, pieces, temps_obstacle, temps_piece, ligne_y, fin
    voie = 1
    x = centre_voie(1)
    distance = 0
    secteur = 0
    pieces_secteur = 0
    pieces_partie = 0
    obstacles = []        # chaque obstacle : [voie, y]
    pieces = []           # chaque piece : [voie, y]
    temps_obstacle = 0
    temps_piece = 1.5
    ligne_y = 0
    fin = ""              # "", "perdu", "quota" ou "gagne"


def terminer(resultat):
    global fin, pieces_totales, debloque
    fin = resultat
    pieces_totales = pieces_totales + pieces_partie
    if resultat == "gagne" and choix == debloque and debloque < 14:
        debloque = debloque + 1
    sauvegarder()


etat = "menu"
nouvelle_partie()

# ---------- boucle principale
while True:
    dt = clock.tick(60) / 1000
    niveau = niveaux[choix]
    nom, vitesse, longueur, quota, intervalle = niveau
    longueur_secteur = longueur / 3

    # --- touches
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if etat == "menu":
                if event.key == pygame.K_LEFT and choix > 0:
                    choix = choix - 1
                if event.key == pygame.K_RIGHT and choix < debloque:
                    choix = choix + 1
                if event.key == pygame.K_c:
                    couleur = (couleur + 1) % len(COULEURS)
                    sauvegarder()
                if event.key == pygame.K_SPACE:
                    nouvelle_partie()
                    etat = "jeu"
            else:
                if event.key == pygame.K_r:
                    nouvelle_partie()
                if event.key == pygame.K_m:
                    nouvelle_partie()
                    etat = "menu"
                if fin == "":
                    if event.key in (pygame.K_LEFT, pygame.K_q) and voie > 0:
                        voie = voie - 1
                    if event.key in (pygame.K_RIGHT, pygame.K_d) and voie < 2:
                        voie = voie + 1

    # --- mise a jour du jeu
    if etat == "jeu" and fin == "":
        distance = distance + vitesse * dt
        ligne_y = (ligne_y + vitesse * dt) % 80
        # le vaisseau glisse vers le centre de sa voie
        x = x + (centre_voie(voie) - x) * min(1, 14 * dt)

        # nouveaux obstacles (1 ou 2 voies sur 3, donc il y a toujours un passage)
        temps_obstacle = temps_obstacle - dt
        if temps_obstacle <= 0:
            temps_obstacle = intervalle
            for v in random.sample([0, 1, 2], random.choice([1, 1, 2])):
                obstacles.append([v, -70])

        # nouvelles pieces : une ligne de 5 sur une voie
        temps_piece = temps_piece - dt
        if temps_piece <= 0:
            temps_piece = random.uniform(1.2, 2)
            v = random.randint(0, 2)
            for i in range(5):
                pieces.append([v, -30 - i * 55])

        # deplacement
        for o in obstacles:
            o[1] = o[1] + vitesse * dt
        for p in pieces:
            p[1] = p[1] + vitesse * dt

        # collisions
        vaisseau = pygame.Rect(int(x) - 22, HAUTEUR - 114, 44, 64)
        for o in obstacles:
            rect = pygame.Rect(centre_voie(o[0]) - 40, int(o[1]) + 5, 80, 50)
            if vaisseau.colliderect(rect):
                terminer("perdu")
        for p in pieces[:]:
            rect = pygame.Rect(centre_voie(p[0]) - 12, int(p[1]), 24, 24)
            if vaisseau.colliderect(rect):
                pieces.remove(p)
                pieces_secteur = pieces_secteur + 1
                pieces_partie = pieces_partie + 1

        # on enleve ce qui est sorti de l'ecran
        obstacles = [o for o in obstacles if o[1] < HAUTEUR]
        pieces = [p for p in pieces if p[1] < HAUTEUR]

        # portail de fin de secteur
        if fin == "" and distance >= (secteur + 1) * longueur_secteur:
            if pieces_secteur < quota:
                terminer("quota")
            elif secteur == 2:
                terminer("gagne")
            else:
                secteur = secteur + 1
                pieces_secteur = 0

    # --- affichage
    ecran.fill((10, 12, 24))
    pygame.draw.rect(ecran, (5, 6, 13), (X0, 0, ROUTE, HAUTEUR))
    pygame.draw.line(ecran, BLEU, (X0, 0), (X0, HAUTEUR), 3)
    pygame.draw.line(ecran, BLEU, (X0 + ROUTE, 0), (X0 + ROUTE, HAUTEUR), 3)
    for lx in (X0 + VOIE, X0 + 2 * VOIE):
        for ly in range(-80, HAUTEUR, 80):
            pygame.draw.line(ecran, (40, 48, 90), (lx, ly + ligne_y), (lx, ly + ligne_y + 40), 3)

    # portail
    reste = (secteur + 1) * longueur_secteur - distance
    if etat == "jeu" and reste < HAUTEUR - 50:
        if pieces_secteur >= quota:
            c = VERT
        else:
            c = ORANGE
        pygame.draw.rect(ecran, c, (X0, HAUTEUR - 50 - reste - 5, ROUTE, 10))

    for o in obstacles:
        rect = pygame.Rect(centre_voie(o[0]) - 45, int(o[1]), 90, 60)
        pygame.draw.rect(ecran, ORANGE, rect, border_radius=8)
    for p in pieces:
        pygame.draw.circle(ecran, JAUNE, (centre_voie(p[0]), int(p[1]) + 12), 12)

    forme = [(x, HAUTEUR - 114), (x + 22, HAUTEUR - 50), (x, HAUTEUR - 50), (x - 22, HAUTEUR - 50)]
    pygame.draw.polygon(ecran, COULEURS[couleur], forme)
    pygame.draw.polygon(ecran, BLANC, forme, 2)

    # HUD
    avancement = min(1, distance / longueur)
    pygame.draw.rect(ecran, (30, 36, 70), (X0 + 20, 16, ROUTE - 40, 14))
    pygame.draw.rect(ecran, BLEU, (X0 + 20, 16, (ROUTE - 40) * avancement, 14))
    ecran.blit(police.render(str(int(avancement * 100)) + " %  -  secteur " + str(secteur + 1) + "/3", True, BLANC), (X0 + 20, 36))
    ecran.blit(police.render("Pieces " + str(pieces_secteur) + "/" + str(quota), True, JAUNE), (X0 + ROUTE - 130, 36))
    ecran.blit(police.render(nom, True, BLANC), (X0 + 20, HAUTEUR - 30))

    # alerte si on approche du portail sans le quota (clignote)
    if etat == "jeu" and fin == "" and pieces_secteur < quota and reste < 1200:
        if pygame.time.get_ticks() // 250 % 2 == 0:
            ecrire("QUOTA NON ATTEINT !", LARGEUR // 2, 90, ORANGE)

    # menu
    if etat == "menu":
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((5, 6, 13, 170))
        ecran.blit(voile, (0, 0))
        ecrire("Galaxy Odyssey 2144", LARGEUR // 2, 230, BLANC, grande_police)
        ecrire("<  " + nom + "  >", LARGEUR // 2, 300, JAUNE)
        ecrire("Pieces : " + str(pieces_totales), LARGEUR // 2, 355, BLANC)
        ecrire("C : changer la couleur du vaisseau", LARGEUR // 2, 410, BLANC)
        ecrire("Espace : jouer", LARGEUR // 2, 465, VERT)

    # fin de partie
    if fin != "":
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((5, 6, 13, 200))
        ecran.blit(voile, (0, 0))
        if fin == "gagne":
            ecrire("Niveau termine !", LARGEUR // 2, HAUTEUR // 2 - 20, VERT, grande_police)
        elif fin == "perdu":
            ecrire("Vaisseau detruit", LARGEUR // 2, HAUTEUR // 2 - 20, ORANGE, grande_police)
        else:
            ecrire("Quota de pieces insuffisant", LARGEUR // 2, HAUTEUR // 2 - 20, ORANGE, grande_police)
        ecrire("R pour rejouer  -  M pour le menu", LARGEUR // 2, HAUTEUR // 2 + 30, BLANC)

    pygame.display.flip()
