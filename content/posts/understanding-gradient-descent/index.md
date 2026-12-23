---
title: Understanding Gradient Descent
summary: How the learning rate decides whether gradient descent crawls, converges or blows up.
date: 2026-12-23
draft: true
categories: [ai-machine-learning]
tags: [Optimization, Gradient Descent]
math: true
---

_Demo draft, written to test the site._

## Motivation

A learning rate that is too small makes gradient descent crawl, and one that is too large makes the loss explode. On a simple quadratic we can work out exactly where that line falls, then check it with a few lines of Python.

## Core Concept

To minimize a differentiable function \(f\), gradient descent repeatedly steps against the gradient, scaled by a learning rate \(\eta > 0\):

$$
w_{t+1} = w_t - \eta \nabla f(w_t)
$$

Take a quadratic with one curvature \(\lambda_i > 0\) per coordinate:

$$
f(w) = \frac{1}{2} \sum_{i=1}^{d} \lambda_i w_i^2
     = \frac{1}{2}\, w^\top
       \begin{bmatrix} \lambda_1 & & \\ & \ddots & \\ & & \lambda_d \end{bmatrix} w
$$

Each coordinate then evolves on its own:

$$
\begin{aligned}
w_{t+1,i} &= w_{t,i} - \eta \lambda_i w_{t,i} \\
          &= (1 - \eta \lambda_i)\, w_{t,i} \\
          &= (1 - \eta \lambda_i)^{t+1}\, w_{0,i}
\end{aligned}
$$

This shrinks to zero for every starting point only if \(|1 - \eta \lambda_i| < 1\) for all \(i\), which gives the condition

$$
0 < \eta < \frac{2}{\lambda_{\max}}
$$

## Implementation

The update is one line of NumPy. Here the curvatures are 1 and 10, so the limit is \(2 / 10 = 0.2\).

```python
import numpy as np

curvatures = np.array([1.0, 10.0])


def gradient_descent(learning_rate, steps=50):
    w = np.array([1.0, 1.0])
    for _ in range(steps):
        w = w - learning_rate * curvatures * w
    return 0.5 * np.sum(curvatures * w**2)


for learning_rate in (0.01, 0.18, 0.21):
    print(f"eta={learning_rate}: loss after 50 steps = {gradient_descent(learning_rate):.3g}")
```

## Experiments

All three runs start at \(w_0 = (1, 1)\), where the loss is 5.5.

{{< figure src="loss.svg" alt="Line chart of loss on a log scale over 50 steps. With learning rate 0.01 the loss falls slowly, with 0.18 it drops steadily to about 2e-9, and with 0.21 it grows to about 69,000." caption="Loss over 50 steps. Crossing the limit of 0.2 turns steady convergence into divergence." >}}

| Learning rate | Loss after 50 steps | Outcome           |
| ------------- | ------------------- | ----------------- |
| 0.01          | 0.183               | Converges slowly  |
| 0.18          | 2.22 × 10⁻⁹         | Converges quickly |
| 0.21          | 6.89 × 10⁴          | Diverges          |

To reproduce the figure and the table, run `uv run plot.py` in this post's folder.

## Discussion

The exact limit holds for this quadratic, where the curvature is constant. In a neural network the curvature changes during training, so the limit is only a guide there.

## Key Takeaways

- The steepest direction limits how large the learning rate can be.
- With a small learning rate, the flattest direction is the slowest to converge.

## References

1. Boyd, S. and Vandenberghe, L. (2004). [_Convex Optimization_](https://stanford.edu/~boyd/cvxbook/). Cambridge University Press.
2. Goh, G. (2017). [Why Momentum Really Works](https://distill.pub/2017/momentum/). _Distill_. [doi:10.23915/distill.00006](https://doi.org/10.23915/distill.00006)
