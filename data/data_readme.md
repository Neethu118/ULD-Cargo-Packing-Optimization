# Data

The five case files in this folder are subsets of the FedEx cargo dataset made publicly available by the IIT Madras FedEx SMART Centre:

**Source:** https://github.com/ShubhamAggarwal6105/Fed-Ex-Mid/blob/main/input.txt  
**Credit:** Nafsa Saju, FedEx SMART Centre, IIT Madras

Each case is a strict subset of the next — Case 1 is the smallest, Case 5 is the largest. They were constructed by taking increasing subsets of the full 400-package pool, keeping the same 6 ULDs.

| File | Packages | ULDs | K |
|------|----------|------|---|
| case1.txt | 40 | 2 | 40 |
| case2.txt | 60 | 3 | 40 |
| case3.txt | 17 | 2 | 40 |
| case4.txt | 45 | 2 | 40 |
| case5.txt | 70 | 3 | 40 |

Note: The original dataset uses K=5000. We use K=40 because the cases here are subsets of the full problem, and the original K is calibrated for 400 packages across 6 ULDs.

---

## File Format

All files follow the same format as the original FedEx dataset:

```
<K>
<number of ULDs>
<ULD id>,<length>,<width>,<height>,<weight_limit>
...
<number of packages>
<package id>,<length>,<width>,<height>,<weight>,<type>,<cost>
...
```

### Field descriptions

**ULD line:**
- `id` — unique identifier (e.g. `ULD1`)
- `length`, `width`, `height` — dimensions in cm
- `weight_limit` — maximum weight capacity in kg

**Package line:**
- `id` — unique identifier (e.g. `P-1`)
- `length`, `width`, `height` — dimensions in cm
- `weight` — weight in kg
- `type` — either `Priority` or `Economy`
- `cost` — delay cost if the package is not packed; use `-` for priority packages (they must always be packed)

### Example

```
40
2
ULD1,300,250,200,2000
ULD2,350,300,220,2500
5
P-1,50,40,30,10,Priority,-
P-2,60,50,40,15,Economy,120
P-3,45,35,25,8,Economy,95
P-4,70,60,50,20,Priority,-
P-5,30,25,20,5,Economy,60
```

---

## Using your own data

To run the notebook on a different dataset:

1. Format your file exactly as shown above
2. In **Cell 2** of the notebook, change the filename:
   ```python
   INPUT_FILE = "your_file.txt"   # replace with your filename
   ```
3. Re-run from Cell 2 onwards

The notebook will work on any file in this format regardless of the number of packages or ULDs.