from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb://localhost:27017/")
db = client["ecommerceDB"]

produits = db["produits"]
clients = db["clients"]
commandes = db["commandes"]

# II
# 1. Créez une commande
def create_commande():
    print("\nCreation d'une nouvelle commande \n")
    nom = input("\n entrez le nom de client : ").strip()
    cli_exist = clients.find_one({"nom": nom})
    if not cli_exist:
        print("client non trouve.")
        return
    print("\nproduits disponibles:")
    produits_l = list(produits.find())
    for i, produit in enumerate(produits_l, 1):
        print(f"{i}. {produit['nom']} - {produit['prix']} dh - Stock: {produit['stock']}")
    panier = []
    while True:
        nom_prod = input("produit a ajouter (ou 'fin'): ").strip()
        if nom_prod.lower().strip() == "fin":
            break
        qte = int(input("Quantite : "))
        prod = produits.find_one({"nom": nom_prod })
        if not prod:
            print("Produit non trouve")
            continue
        if prod.get("stock", 0) < qte:
            print("Stock insuffisant")
            continue
        panier.append({
            "nom": prod["nom"],
            "quantite": qte,
            "prix_unit": prod["prix"]
        })
        if not panier:
            print("Aucun produit ajoute")
            return
        for item in panier:
            total = sum(item["quantite"] * item["prix_unit"] for item in panier)
        #total = sum(item["quantite"] * item["prix_unit"] for item in panier)
      
        newcommande= {
            "client": nom,
            "produits": panier,
            "date_commande": datetime.now(),
            "statut": "en cours",
            "montant_total": total
        }
        res = commandes.insert_one(newcommande)
        print(f"commande cree")
        for item in panier:
            produits.update_one(
            {"nom": item["nom"]},
            {"$inc": {"stock": -item["quantite"]}}
            )
            print("Stock mis à jour avec succès.\n")



# 2 Affichez tous les produits de la collection produits
def afficher_produits():
    prods = produits.find()
    for produit in prods:
        print(f"Nom: {produit['nom']}, Catégorie: {produit['categorie']}, "
              f"Prix: {produit['prix']} , Stock: {produit['stock']}")

# 3. Recherchez toutes les commandes d’un client spécifique (saisi par l’utilisateur).
def rechercher_commandes():
    nom_cli = input("entrez le nom du client : ").strip()
    res = commandes.find({"client": nom_cli}) 
    if not res:
        print("client non trouve")
    else:
        commandes_l = list(commandes.find({"client": nom_cli}))
        if commandes_l: 
            print(f"\nCommandes de {nom_cli} :")
            for c in commandes_l:
                print("- Produits :")
                for p in c["produits"]:
                    print(f"   • {p['nom']} (x{p['quantite']}) - {p['prix_unit']} dh")
                print(f"  - Date : {c['date_commande']} - Total : {c['montant_total']} dh - Statut : {c['statut']}\n")
        else:
            print("Aucune commande trouvée pour ce client.")
        

# 4. Recherchez les commandes ayant le statut : livrée.
def commandes_livrees():
    print("\n Commandes livrées :")
    commande_l=commandes.find({"statut": "livrée"})
    if commande_l:
        for c in commande_l:
            print(f"- Client : {c['client']} - Total : {c['montant_total']}")
    else :
        print("commande non trouve")

# 5. Mettez à jour un produit choisi par son nom.
def up_produit():
    nom = input("Nom du produit a modifier : ")
    res = produits.find_one({"nom": nom})
    if res:
        new_prix = float(input("new prix : "))
        produits.update_one({"nom": nom}, {"$set": {"prix": new_prix}})
        print("Produit mis a jour !")
    else :
        print("prod non trouve")

# 6. Ajoutez un nouveau champ disponible pour tous les produits ayant une valeur par défaut true.
def disponible():
    produits.update_many({}, {"$set": {"disponible": True}})

# 7. Supprimez une commande en fonction du produit et du client.
def delete_commande():
    nomcli = input("Nom du client : ")
    nomprod = input("Nom du produit : ")
    t=commandes.find_one({"client": nomcli, "produits.nom": nomprod})
    if not t:
        print("Client et produit non trouve")
    else:
        commandes.delete_one(t)
        print("Commande supprimee")

# 8. Supprimez tous les commandes d’un client donné.
def sup_commandes_cli():
    nom = input("Nom du client : ")
    t=list(commandes.find({"client": nom}))
    if not t:
        print("Client non trouve")
    else:
        commandes.delete_many({"client": nom})
        print(f"Commandes supprimees")

# 9. Affichez les commandes triées par date de la commande (du plus récent au plus ancien).
def trier_date_commandes():
    for c in commandes.find().sort("date_commande", -1):
        print(f"- {c['client']} | {c['date_commande']} | {c['montant_total']} Dh")

# 10. Affichez seulement les produits disponibles.
def produits_disponibles():
    for p in produits.find({"disponible": True}):
        print(f"- {p['nom']} - Prix : {p['prix']} - Stock : {p['stock']}")

# 11. Implémentez un menu en console permettant à l’utilisateur de :
def menu():
    while True:
        print("\n--- MENU ---")
        print("1. Ajouter une commande")
        print("2. Afficher tous les produits")
        print("3. Afficher les produits disponibles")
        print("4. Rechercher commande par client")
        print("5. Mettre à jour un produit")
        print("6. Supprimer une commande")
        print("7. Supprimer les commandes d’un client")
        print("8. Trier les commandes par date")
        print("9. Quitter")
        choix = input("Choix : ")
        if choix == "1":
            create_commande()
        elif choix == "2":
            afficher_produits()
        elif choix == "3":
            produits_disponibles()
        elif choix == "4":
            rechercher_commandes()
        elif choix == "5":
            up_produit()
        elif choix == "6":
            delete_commande()
        elif choix == "7":
            sup_commandes_cli()
        elif choix == "8":
            trier_date_commandes()
        elif choix == "9":
            print("vous avez quitter")
            break
        else:
            print("choix invalide")

menu()





   



