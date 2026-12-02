#ifndef CONFUSION_MATRIX_H
#define CONFUSION_MATRIX_H

void printConfusionMatrix(void);
void classifyAndUpdateConfusionMatrix(uint8_t*, int);
void resetConfusionMatrix(void);
int predict_one(int x, int y, int z);
uint8_t max_prediction(int8_t predictions[10]);

#endif
