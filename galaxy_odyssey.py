"""
Galaxy Odyssey 2144
Q / fleche gauche, D / fleche droite : changer de voie
R : rejouer      Echap : quitter
"""
import random
import sys
import pygame

L, H, FPS = 600, 800, 60
VOIE = L // 3  # largeur d'une voie

NIVEAU = {"nom": "Terre 2144 - Niveau 1", "vitesse": 350,
          "longueur": 15000, "quota": 15, "intervalle": 0.9}

FOND, BLANC = (5, 6, 13), (232, 236, 245)
BLEU, ORANGE, VERT, JAUNE = (61, 165, 255), (255, 106, 43), (61, 220, 151), (255, 215, 64)


def centre(voie):
    return voie * VOIE + VOIE // 2


class Pool:
    """Des rectangles qu'on reutilise au lieu d'en creer a chaque fois."""
    def __init__(self, n, w, h):
        self.rects = [pygame.Rect(0, 0, w, h) for _ in range(n)]
        self.actif = [False] * n

    def ajouter(self, voie, y):
        for i in range(len(self.rects)):
            if not self.actif[i]:
                self.actif[i] = True
                self.rects[i].centerx = centre(voie)
                self.rects[i].y = y
                return

    def avancer(self, vitesse, dt):
        for i, r in enumerate(self.rects):
            if self.actif[i]:
                r.y += vitesse * dt
                if r.top > H:
                    self.actif[i] = False

    def visibles(self):
        return [(i, r) for i, r in enumerate(self.rects) if self.actif[i]]

    def vider(self):
        self.actif = [False] * len(self.rects)


def main():
    pygame.init()
    ecran = pygame.display.set_mode((L, H))
    pygame.display.set_caption("Galaxy Odyssey 2144")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)
    grande = pygame.font.SysFont(None, 56)

    obstacles, pieces = Pool(12, 90, 60), Pool(40, 24, 24)
    vitesse = NIVEAU["vitesse"]
    vaisseau = pygame.Rect(0, 0, 44, 64)

    def nouvelle_partie():
        obstacles.vider()
        pieces.vider()
        return dict(voie=1, x=float(centre(1)), dist=0.0, score=0,
                    t_obs=0.0, t_pieces=1.5, lignes=0.0, fin=None)

    g = nouvelle_partie()

    while True:
        dt = clock.tick(FPS) / 1000

        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r:
                    g = nouvelle_partie()
                if g["fin"] is None:
                    if e.key in (pygame.K_LEFT, pygame.K_q, pygame.K_a):
                        g["voie"] = max(0, g["voie"] - 1)
                    if e.key in (pygame.K_RIGHT, pygame.K_d):
                        g["voie"] = min(2, g["voie"] + 1)

        if g["fin"] is None:
            g["dist"] += vitesse * dt
            g["lignes"] = (g["lignes"] + vitesse * dt) % 80
            g["x"] += (centre(g["voie"]) - g["x"]) * min(1, 14 * dt)

            # apparition des obstacles (il reste toujours une voie libre)
            g["t_obs"] -= dt
            if g["t_obs"] <= 0:
                g["t_obs"] = NIVEAU["intervalle"]
                for v in random.sample(range(3), random.choice([1, 1, 2])):
                    obstacles.ajouter(v, -70)

            # apparition des pieces : une ligne de 5
            g["t_pieces"] -= dt
            if g["t_pieces"] <= 0:
                g["t_pieces"] = random.uniform(1.8, 2.8)
                v = random.randrange(3)
                for i in range(5):
                    pieces.ajouter(v, -30 - i * 55)

            obstacles.avancer(vitesse, dt)
            pieces.avancer(vitesse, dt)

            vaisseau.midbottom = (int(g["x"]), H - 50)
            for i, r in obstacles.visibles():
                if vaisseau.colliderect(r.inflate(-10, -10)):
                    g["fin"] = "perdu"
            for i, r in pieces.visibles():
                if vaisseau.colliderect(r):
                    pieces.actif[i] = False
                    g["score"] += 1

            if g["dist"] >= NIVEAU["longueur"] and g["fin"] is None:
                g["fin"] = "gagne" if g["score"] >= NIVEAU["quota"] else "quota"

        # ----- affichage
        ecran.fill(FOND)
        for x in (VOIE, 2 * VOIE):
            for y in range(-80, H, 80):
                pygame.draw.line(ecran, (40, 48, 90), (x, y + g["lignes"]), (x, y + g["lignes"] + 40), 3)
        for i, r in obstacles.visibles():
            pygame.draw.rect(ecran, ORANGE, r, border_radius=8)
            pygame.draw.rect(ecran, BLANC, r, 2, border_radius=8)
        for i, r in pieces.visibles():
            pygame.draw.circle(ecran, JAUNE, r.center, 12)
        forme = [vaisseau.midtop, vaisseau.bottomright, vaisseau.midbottom, vaisseau.bottomleft]
        pygame.draw.polygon(ecran, BLEU, forme)
        pygame.draw.polygon(ecran, BLANC, forme, 2)

        # HUD
        prog = min(1.0, g["dist"] / NIVEAU["longueur"])
        pygame.draw.rect(ecran, (30, 36, 70), (20, 16, L - 40, 14), border_radius=7)
        pygame.draw.rect(ecran, BLEU, (20, 16, (L - 40) * prog, 14), border_radius=7)
        ecran.blit(font.render(f"{int(prog * 100)} %", True, BLANC), (20, 36))
        couleur = VERT if g["score"] >= NIVEAU["quota"] else JAUNE
        txt = font.render(f"Pieces {g['score']}/{NIVEAU['quota']}", True, couleur)
        ecran.blit(txt, (L - txt.get_width() - 20, 36))
        ecran.blit(font.render(NIVEAU["nom"], True, BLANC), (20, H - 30))

        # ecran de fin
        if g["fin"]:
            voile = pygame.Surface((L, H), pygame.SRCALPHA)
            voile.fill((5, 6, 13, 200))
            ecran.blit(voile, (0, 0))
            titre, c = {"gagne": ("Niveau termine !", VERT),
                        "perdu": ("Vaisseau detruit", ORANGE),
                        "quota": ("Quota de pieces insuffisant", ORANGE)}[g["fin"]]
            t = grande.render(titre, True, c)
            ecran.blit(t, t.get_rect(center=(L // 2, H // 2 - 20)))
            s = font.render("R pour rejouer  -  Echap pour quitter", True, BLANC)
            ecran.blit(s, s.get_rect(center=(L // 2, H // 2 + 30)))

        pygame.display.flip()


main()
