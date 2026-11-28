# F2b: ajuste de RF/XGBoost e margem D3 (S2/M2, árvore de profundidade 5)

Só treino e CV de 5 folds. O hold-out não foi aberto.

## Busca

| model | config_id | params | pr_auc_fold_mean | pr_auc_fold_sd |
|---|---|---|---|---|
| RF | 10 | {'n_estimators': 300, 'min_samples_leaf': 10, 'max_features': 0.7, 'max_depth': 8} | 0.834 | 0.025 |
| RF | 5 | {'n_estimators': 500, 'min_samples_leaf': 5, 'max_features': 0.7, 'max_depth': 12} | 0.834 | 0.027 |
| RF | 13 | {'n_estimators': 500, 'min_samples_leaf': 5, 'max_features': 0.5, 'max_depth': 12} | 0.834 | 0.027 |
| RF | 4 | {'n_estimators': 200, 'min_samples_leaf': 10, 'max_features': 'sqrt', 'max_depth': None} | 0.833 | 0.024 |
| RF | 1 | {'n_estimators': 500, 'min_samples_leaf': 5, 'max_features': 0.3, 'max_depth': 12} | 0.832 | 0.029 |
| RF | 2 | {'n_estimators': 500, 'min_samples_leaf': 10, 'max_features': 0.3, 'max_depth': 16} | 0.831 | 0.026 |
| RF | 12 | {'n_estimators': 200, 'min_samples_leaf': 20, 'max_features': 0.7, 'max_depth': None} | 0.831 | 0.023 |
| RF | 11 | {'n_estimators': 200, 'min_samples_leaf': 20, 'max_features': 0.7, 'max_depth': 12} | 0.831 | 0.024 |
| RF | 3 | {'n_estimators': 500, 'min_samples_leaf': 1, 'max_features': 0.5, 'max_depth': 8} | 0.828 | 0.032 |
| RF | 7 | {'n_estimators': 300, 'min_samples_leaf': 1, 'max_features': 0.3, 'max_depth': 12} | 0.827 | 0.032 |
| RF | 9 | {'n_estimators': 500, 'min_samples_leaf': 2, 'max_features': 'sqrt', 'max_depth': None} | 0.826 | 0.030 |
| RF | 8 | {'n_estimators': 300, 'min_samples_leaf': 2, 'max_features': 0.7, 'max_depth': 6} | 0.825 | 0.031 |
| RF | 6 | {'n_estimators': 300, 'min_samples_leaf': 1, 'max_features': 0.7, 'max_depth': 12} | 0.824 | 0.033 |
| RF | 15 | {'n_estimators': 500, 'min_samples_leaf': 1, 'max_features': 'sqrt', 'max_depth': 12} | 0.823 | 0.035 |
| RF | 0 | {'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 1, 'max_features': 'sqrt'} | 0.807 | 0.032 |
| RF | 14 | {'n_estimators': 200, 'min_samples_leaf': 1, 'max_features': 0.7, 'max_depth': None} | 0.806 | 0.035 |
| XGB | 4 | {'subsample': 0.8, 'reg_lambda': 5.0, 'n_estimators': 100, 'min_child_weight': 1, 'max_depth': 4, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.838 | 0.028 |
| XGB | 18 | {'subsample': 1.0, 'reg_lambda': 5.0, 'n_estimators': 300, 'min_child_weight': 1, 'max_depth': 3, 'learning_rate': 0.05, 'colsample_bytree': 0.5} | 0.837 | 0.025 |
| XGB | 0 | {'n_estimators': 300, 'max_depth': 4, 'learning_rate': 0.05, 'subsample': 0.8, 'colsample_bytree': 0.8, 'min_child_weight': 1, 'reg_lambda': 1.0} | 0.836 | 0.023 |
| XGB | 13 | {'subsample': 0.8, 'reg_lambda': 0.5, 'n_estimators': 500, 'min_child_weight': 1, 'max_depth': 3, 'learning_rate': 0.05, 'colsample_bytree': 1.0} | 0.836 | 0.022 |
| XGB | 24 | {'subsample': 0.8, 'reg_lambda': 5.0, 'n_estimators': 300, 'min_child_weight': 5, 'max_depth': 2, 'learning_rate': 0.1, 'colsample_bytree': 0.5} | 0.835 | 0.025 |
| XGB | 20 | {'subsample': 0.8, 'reg_lambda': 0.5, 'n_estimators': 300, 'min_child_weight': 5, 'max_depth': 4, 'learning_rate': 0.02, 'colsample_bytree': 0.8} | 0.835 | 0.027 |
| XGB | 21 | {'subsample': 0.6, 'reg_lambda': 0.5, 'n_estimators': 200, 'min_child_weight': 3, 'max_depth': 5, 'learning_rate': 0.02, 'colsample_bytree': 1.0} | 0.835 | 0.027 |
| XGB | 9 | {'subsample': 0.8, 'reg_lambda': 10.0, 'n_estimators': 100, 'min_child_weight': 1, 'max_depth': 6, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.835 | 0.026 |
| XGB | 16 | {'subsample': 1.0, 'reg_lambda': 10.0, 'n_estimators': 100, 'min_child_weight': 3, 'max_depth': 3, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.835 | 0.025 |
| XGB | 6 | {'subsample': 0.8, 'reg_lambda': 0.5, 'n_estimators': 300, 'min_child_weight': 5, 'max_depth': 4, 'learning_rate': 0.02, 'colsample_bytree': 1.0} | 0.835 | 0.027 |
| XGB | 2 | {'subsample': 1.0, 'reg_lambda': 5.0, 'n_estimators': 500, 'min_child_weight': 3, 'max_depth': 6, 'learning_rate': 0.02, 'colsample_bytree': 0.5} | 0.834 | 0.025 |
| XGB | 25 | {'subsample': 1.0, 'reg_lambda': 10.0, 'n_estimators': 100, 'min_child_weight': 3, 'max_depth': 6, 'learning_rate': 0.1, 'colsample_bytree': 0.5} | 0.834 | 0.025 |
| XGB | 8 | {'subsample': 0.8, 'reg_lambda': 10.0, 'n_estimators': 100, 'min_child_weight': 1, 'max_depth': 5, 'learning_rate': 0.05, 'colsample_bytree': 0.8} | 0.833 | 0.027 |
| XGB | 17 | {'subsample': 0.6, 'reg_lambda': 0.5, 'n_estimators': 500, 'min_child_weight': 3, 'max_depth': 5, 'learning_rate': 0.02, 'colsample_bytree': 1.0} | 0.833 | 0.025 |
| XGB | 23 | {'subsample': 0.8, 'reg_lambda': 0.5, 'n_estimators': 300, 'min_child_weight': 10, 'max_depth': 2, 'learning_rate': 0.1, 'colsample_bytree': 1.0} | 0.833 | 0.025 |
| XGB | 7 | {'subsample': 0.8, 'reg_lambda': 10.0, 'n_estimators': 300, 'min_child_weight': 3, 'max_depth': 4, 'learning_rate': 0.02, 'colsample_bytree': 0.5} | 0.832 | 0.024 |
| XGB | 1 | {'subsample': 0.8, 'reg_lambda': 10.0, 'n_estimators': 200, 'min_child_weight': 10, 'max_depth': 4, 'learning_rate': 0.05, 'colsample_bytree': 1.0} | 0.831 | 0.030 |
| XGB | 14 | {'subsample': 0.6, 'reg_lambda': 10.0, 'n_estimators': 300, 'min_child_weight': 5, 'max_depth': 4, 'learning_rate': 0.1, 'colsample_bytree': 0.5} | 0.831 | 0.026 |
| XGB | 10 | {'subsample': 0.6, 'reg_lambda': 5.0, 'n_estimators': 200, 'min_child_weight': 3, 'max_depth': 5, 'learning_rate': 0.1, 'colsample_bytree': 1.0} | 0.830 | 0.024 |
| XGB | 5 | {'subsample': 0.8, 'reg_lambda': 10.0, 'n_estimators': 200, 'min_child_weight': 10, 'max_depth': 6, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.829 | 0.023 |
| XGB | 22 | {'subsample': 1.0, 'reg_lambda': 0.5, 'n_estimators': 200, 'min_child_weight': 3, 'max_depth': 5, 'learning_rate': 0.1, 'colsample_bytree': 0.5} | 0.829 | 0.023 |
| XGB | 11 | {'subsample': 1.0, 'reg_lambda': 1.0, 'n_estimators': 100, 'min_child_weight': 10, 'max_depth': 5, 'learning_rate': 0.05, 'colsample_bytree': 0.5} | 0.829 | 0.025 |
| XGB | 15 | {'subsample': 0.8, 'reg_lambda': 5.0, 'n_estimators': 300, 'min_child_weight': 5, 'max_depth': 4, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.829 | 0.024 |
| XGB | 19 | {'subsample': 0.8, 'reg_lambda': 5.0, 'n_estimators': 500, 'min_child_weight': 5, 'max_depth': 5, 'learning_rate': 0.05, 'colsample_bytree': 0.8} | 0.826 | 0.025 |
| XGB | 3 | {'subsample': 1.0, 'reg_lambda': 0.5, 'n_estimators': 200, 'min_child_weight': 1, 'max_depth': 5, 'learning_rate': 0.1, 'colsample_bytree': 0.8} | 0.826 | 0.026 |
| XGB | 12 | {'subsample': 0.8, 'reg_lambda': 0.5, 'n_estimators': 100, 'min_child_weight': 1, 'max_depth': 6, 'learning_rate': 0.02, 'colsample_bytree': 0.5} | 0.824 | 0.027 |

## OOF antes e depois do ajuste

| model | auc | pr_auc | threshold_f2 | recall | f1 | threshold_f1 | f1opt_recall | f1opt_f1 | fold_pr_auc_mean | fold_pr_auc_sd | fold_recall_sd | fold_f1_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RF_tuned | 0.881 | 0.831 | 0.281 | 0.871 | 0.709 | 0.525 | 0.767 | 0.757 | 0.834 | 0.025 | 0.039 | 0.011 |
| XGB_tuned | 0.885 | 0.833 | 0.292 | 0.872 | 0.712 | 0.551 | 0.768 | 0.759 | 0.838 | 0.028 | 0.030 | 0.012 |
| RF_before | 0.867 | 0.805 | 0.168 | 0.863 | 0.678 | 0.436 | 0.738 | 0.733 | 0.807 | 0.032 | 0.030 | 0.013 |
| XGB_before | 0.882 | 0.833 | 0.243 | 0.880 | 0.691 | 0.543 | 0.768 | 0.759 | 0.836 | 0.023 | 0.034 | 0.007 |
| LR | 0.888 | 0.831 | 0.279 | 0.895 | 0.703 | 0.494 | 0.781 | 0.756 | 0.833 | 0.017 | 0.029 | 0.010 |
| TREE | 0.865 | 0.805 | 0.147 | 0.873 | 0.664 | 0.434 | 0.729 | 0.738 | 0.794 | 0.029 | 0.041 | 0.020 |

## Margem da árvore (prof. 5)

| reference | is_best_ref | convention | recall_tree | recall_ref | d_recall | d_recall_ci_lo | d_recall_ci_hi | fold_sd_d_recall | f1_tree | f1_ref | d_f1 | d_f1_ci_lo | d_f1_ci_hi | fold_sd_d_f1 | d_auc | d_pr_auc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LR | False | F2 (beta=2) | 0.873 | 0.895 | -0.022 | -0.035 | -0.010 | 0.027 | 0.664 | 0.703 | -0.039 | -0.049 | -0.029 | 0.021 | -0.023 | -0.026 |
| LR | False | F1 | 0.729 | 0.781 | -0.052 | -0.073 | -0.032 | 0.036 | 0.738 | 0.756 | -0.018 | -0.033 | -0.002 | 0.018 | -0.023 | -0.026 |
| RF_tuned | False | F2 (beta=2) | 0.873 | 0.871 | 0.003 | -0.008 | 0.013 | 0.021 | 0.664 | 0.709 | -0.045 | -0.054 | -0.035 | 0.020 | -0.016 | -0.026 |
| RF_tuned | False | F1 | 0.729 | 0.767 | -0.038 | -0.053 | -0.024 | 0.038 | 0.738 | 0.757 | -0.019 | -0.030 | -0.009 | 0.009 | -0.016 | -0.026 |
| XGB_tuned | True | F2 (beta=2) | 0.873 | 0.872 | 0.002 | -0.011 | 0.014 | 0.024 | 0.664 | 0.712 | -0.048 | -0.058 | -0.038 | 0.019 | -0.019 | -0.028 |
| XGB_tuned | True | F1 | 0.729 | 0.768 | -0.039 | -0.053 | -0.023 | 0.036 | 0.738 | 0.759 | -0.021 | -0.033 | -0.010 | 0.004 | -0.019 | -0.028 |

## Sensibilidade (referência = melhor)

| X_pp | convention | d_recall_pp | recall_ok | d_f1_pp | f1_ok |
|---|---|---|---|---|---|
| 5 | F2 (beta=2) | 0.176 | True | -4.797 | True |
| 5 | F1 | -3.870 | True | -2.126 | True |
| 5 | TODAS (as 4 verificações) | nan | True | nan | nan |
| 3 | F2 (beta=2) | 0.176 | True | -4.797 | False |
| 3 | F1 | -3.870 | False | -2.126 | True |
| 3 | TODAS (as 4 verificações) | nan | False | nan | nan |