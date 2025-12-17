"""
Лабораторийн ажил № 3 - Удирдлагатай сургалтын алгоритмууд
Чихрийн шижин өвчнийг таних загвар
Decision Tree, KNN, SVM, Random Forest алгоритмуудын харьцуулалт
"""

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn import metrics
import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================================
# 1. ӨГӨГДӨЛ УНШИЖ БЭЛТГЭХ
# ============================================================================

def load_and_prepare_data():
    """Өгөгдлийг уншиж бэлтгэх"""
    print("="*70)
    print("📊 ӨГӨГДӨЛ БЭЛТГЭХ")
    print("="*70)
    
    # Баганын нэрс
    col_names = ['pregnant', 'glucose', 'bp', 'skin', 'insulin', 'bmi', 'pedigree', 'age', 'label']
    
    # Өгөгдөл уншиж үзэх (хэрэв байвал)
    try:
        pima = pd.read_csv("pima-indians-diabetes.csv", header=None, names=col_names)
        print("\n✓ Өгөгдөл амжилттай уншигдлаа!")
    except FileNotFoundError:
        print("\n⚠️ pima-indians-diabetes.csv файл олдсонгүй!")
        print("Жишээ өгөгдөл үүсгэж байна...\n")
        
        # Жишээ өгөгдөл үүсгэх
        np.random.seed(42)
        n_samples = 768
        
        data = {
            'pregnant': np.random.randint(0, 15, n_samples),
            'glucose': np.random.randint(50, 200, n_samples),
            'bp': np.random.randint(40, 120, n_samples),
            'skin': np.random.randint(0, 100, n_samples),
            'insulin': np.random.randint(0, 800, n_samples),
            'bmi': np.random.uniform(15, 50, n_samples),
            'pedigree': np.random.uniform(0.1, 2.5, n_samples),
            'age': np.random.randint(21, 80, n_samples),
        }
        
        # Label үүсгэх (glucose, bmi, age дээр үндэслэн)
        labels = []
        for i in range(n_samples):
            score = 0
            if data['glucose'][i] > 140:
                score += 1
            if data['bmi'][i] > 30:
                score += 1
            if data['age'][i] > 50:
                score += 1
            if data['pregnant'][i] > 8:
                score += 1
            
            # Санамсаргүй шуугиан нэмэх
            if np.random.random() < 0.2:
                labels.append(np.random.randint(0, 2))
            else:
                labels.append(1 if score >= 2 else 0)
        
        data['label'] = labels
        pima = pd.DataFrame(data)
        
        print("✓ Жишээ өгөгдөл үүсгэгдлээ!")
    
    # Өгөгдлийн мэдээлэл
    print(f"\nӨгөгдлийн хэмжээ: {pima.shape}")
    print(f"Багана: {pima.shape[1]}")
    print(f"Мөр: {pima.shape[0]}")
    
    print("\n📋 Эхний 5 мөр:")
    print(pima.head())
    
    print("\n📊 Ангиллын тархалт:")
    print(pima['label'].value_counts())
    print(f"\nЧихрийн шижинтэй: {pima['label'].sum()} ({pima['label'].sum()/len(pima)*100:.1f}%)")
    print(f"Эрүүл: {len(pima) - pima['label'].sum()} ({(len(pima)-pima['label'].sum())/len(pima)*100:.1f}%)")
    
    return pima


# ============================================================================
# 2. ЗАГВАРУУДЫГ СУРГАХ БА ҮНЭЛЭХ
# ============================================================================

def train_and_evaluate_models(X_train, X_test, y_train, y_test):
    """Янз бүрийн загваруудыг сургаж үнэлэх"""
    
    results = {}
    
    print("\n" + "="*70)
    print("🤖 ЗАГВАРУУДЫГ СУРГАЖ БАЙНА")
    print("="*70)
    
    # -------------------------------------------------------------------------
    # 1. Decision Tree (Шийдвэрийн мод)
    # -------------------------------------------------------------------------
    print("\n1️⃣ Decision Tree Classifier")
    print("-" * 70)
    
    dt_clf = DecisionTreeClassifier(random_state=42)
    dt_clf.fit(X_train, y_train)
    dt_pred = dt_clf.predict(X_test)
    
    dt_accuracy = metrics.accuracy_score(y_test, dt_pred)
    dt_precision = metrics.precision_score(y_test, dt_pred)
    dt_recall = metrics.recall_score(y_test, dt_pred)
    dt_f1 = metrics.f1_score(y_test, dt_pred)
    
    print(f"Accuracy:  {dt_accuracy:.4f}")
    print(f"Precision: {dt_precision:.4f}")
    print(f"Recall:    {dt_recall:.4f}")
    print(f"F1-Score:  {dt_f1:.4f}")
    
    results['Decision Tree'] = {
        'model': dt_clf,
        'predictions': dt_pred,
        'accuracy': dt_accuracy,
        'precision': dt_precision,
        'recall': dt_recall,
        'f1': dt_f1
    }
    
    # -------------------------------------------------------------------------
    # 2. KNN (K-Nearest Neighbors)
    # -------------------------------------------------------------------------
    print("\n2️⃣ K-Nearest Neighbors (KNN)")
    print("-" * 70)
    
    knn_clf = KNeighborsClassifier(n_neighbors=5)
    knn_clf.fit(X_train, y_train)
    knn_pred = knn_clf.predict(X_test)
    
    knn_accuracy = metrics.accuracy_score(y_test, knn_pred)
    knn_precision = metrics.precision_score(y_test, knn_pred)
    knn_recall = metrics.recall_score(y_test, knn_pred)
    knn_f1 = metrics.f1_score(y_test, knn_pred)
    
    print(f"Accuracy:  {knn_accuracy:.4f}")
    print(f"Precision: {knn_precision:.4f}")
    print(f"Recall:    {knn_recall:.4f}")
    print(f"F1-Score:  {knn_f1:.4f}")
    
    results['KNN'] = {
        'model': knn_clf,
        'predictions': knn_pred,
        'accuracy': knn_accuracy,
        'precision': knn_precision,
        'recall': knn_recall,
        'f1': knn_f1
    }
    
    # -------------------------------------------------------------------------
    # 3. SVM (Support Vector Machine)
    # -------------------------------------------------------------------------
    print("\n3️⃣ Support Vector Machine (SVM)")
    print("-" * 70)
    
    svm_clf = SVC(kernel='rbf', random_state=42)
    svm_clf.fit(X_train, y_train)
    svm_pred = svm_clf.predict(X_test)
    
    svm_accuracy = metrics.accuracy_score(y_test, svm_pred)
    svm_precision = metrics.precision_score(y_test, svm_pred)
    svm_recall = metrics.recall_score(y_test, svm_pred)
    svm_f1 = metrics.f1_score(y_test, svm_pred)
    
    print(f"Accuracy:  {svm_accuracy:.4f}")
    print(f"Precision: {svm_precision:.4f}")
    print(f"Recall:    {svm_recall:.4f}")
    print(f"F1-Score:  {svm_f1:.4f}")
    
    results['SVM'] = {
        'model': svm_clf,
        'predictions': svm_pred,
        'accuracy': svm_accuracy,
        'precision': svm_precision,
        'recall': svm_recall,
        'f1': svm_f1
    }
    
    # -------------------------------------------------------------------------
    # 4. Random Forest
    # -------------------------------------------------------------------------
    print("\n4️⃣ Random Forest Classifier")
    print("-" * 70)
    
    rf_clf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_clf.fit(X_train, y_train)
    rf_pred = rf_clf.predict(X_test)
    
    rf_accuracy = metrics.accuracy_score(y_test, rf_pred)
    rf_precision = metrics.precision_score(y_test, rf_pred)
    rf_recall = metrics.recall_score(y_test, rf_pred)
    rf_f1 = metrics.f1_score(y_test, rf_pred)
    
    print(f"Accuracy:  {rf_accuracy:.4f}")
    print(f"Precision: {rf_precision:.4f}")
    print(f"Recall:    {rf_recall:.4f}")
    print(f"F1-Score:  {rf_f1:.4f}")
    
    results['Random Forest'] = {
        'model': rf_clf,
        'predictions': rf_pred,
        'accuracy': rf_accuracy,
        'precision': rf_precision,
        'recall': rf_recall,
        'f1': rf_f1
    }
    
    return results


# ============================================================================
# 3. ҮР ДҮНГ ХАРЬЦУУЛАХ
# ============================================================================

def compare_results(results):
    """Загваруудын үр дүнг харьцуулах"""
    
    print("\n" + "="*70)
    print("📊 ЗАГВАРУУДЫН ХАРЬЦУУЛАЛТ")
    print("="*70)
    
    # Хүснэгт үүсгэх
    comparison_data = []
    for model_name, result in results.items():
        comparison_data.append({
            'Загвар': model_name,
            'Accuracy': f"{result['accuracy']:.4f}",
            'Precision': f"{result['precision']:.4f}",
            'Recall': f"{result['recall']:.4f}",
            'F1-Score': f"{result['f1']:.4f}"
        })
    
    df_comparison = pd.DataFrame(comparison_data)
    print("\n")
    print(df_comparison.to_string(index=False))
    
    # Хамгийн сайн загвар олох
    best_model = max(results.items(), key=lambda x: x[1]['accuracy'])
    print("\n" + "="*70)
    print(f"🏆 ХАМГИЙН САЙН ЗАГВАР: {best_model[0]}")
    print(f"   Accuracy: {best_model[1]['accuracy']:.4f}")
    print("="*70)
    
    return df_comparison


# ============================================================================
# 4. CONFUSION MATRIX ХАРУУЛАХ
# ============================================================================

def show_confusion_matrices(results, y_test):
    """Confusion matrix-ийг харуулах"""
    
    print("\n" + "="*70)
    print("📈 CONFUSION MATRICES")
    print("="*70)
    
    for model_name, result in results.items():
        print(f"\n{model_name}:")
        print("-" * 70)
        
        cm = metrics.confusion_matrix(y_test, result['predictions'])
        print(cm)
        
        print(f"\nTrue Negatives:  {cm[0][0]}")
        print(f"False Positives: {cm[0][1]}")
        print(f"False Negatives: {cm[1][0]}")
        print(f"True Positives:  {cm[1][1]}")


# ============================================================================
# 5. CLASSIFICATION REPORT
# ============================================================================

def show_classification_reports(results, y_test):
    """Classification report харуулах"""
    
    print("\n" + "="*70)
    print("📋 CLASSIFICATION REPORTS")
    print("="*70)
    
    for model_name, result in results.items():
        print(f"\n{model_name}:")
        print("-" * 70)
        print(metrics.classification_report(y_test, result['predictions'], 
                                            target_names=['Эрүүл', 'Чихрийн шижинтэй']))


# ============================================================================
# ҮНДСЭН ПРОГРАМ
# ============================================================================

def main():
    print("\n" + "="*70)
    print("🏥 ЧИХРИЙН ШИЖИН ӨВЧНИЙГ ТАНИХ ЗАГВАР")
    print("Удирдлагатай сургалтын алгоритмууд")
    print("="*70)
    
    # 1. Өгөгдөл бэлтгэх
    pima = load_and_prepare_data()
    
    # 2. Шинж чанар болон ангиллыг салгах
    feature_cols = ['pregnant', 'insulin', 'bmi', 'age', 'glucose', 'bp', 'pedigree']
    X = pima[feature_cols]  # Өгөгдлийн шинж чанар
    y = pima['label']       # Ангилал
    
    # 3. Сургалт ба тест өгөгдөлд хуваах
    print("\n" + "="*70)
    print("🔀 ӨГӨГДЛИЙГ ХУВААХ")
    print("="*70)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=1)
    print(f"\nСургалтын өгөгдөл: {X_train.shape[0]} ({70}%)")
    print(f"Тестийн өгөгдөл:   {X_test.shape[0]} ({30}%)")
    
    # 4. Загваруудыг сургаж үнэлэх
    results = train_and_evaluate_models(X_train, X_test, y_train, y_test)
    
    # 5. Үр дүнг харьцуулах
    comparison_df = compare_results(results)
    
    # 6. Confusion matrices харуулах
    show_confusion_matrices(results, y_test)
    
    # 7. Classification reports харуулах
    show_classification_reports(results, y_test)
    
 

if __name__ == "__main__":
    main()
