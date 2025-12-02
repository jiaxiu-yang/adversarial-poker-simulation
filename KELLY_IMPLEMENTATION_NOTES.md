# Strict Kelly Criterion Implementation

## Date: October 28, 2025

## Changes Made

### 1. **Separated Betting Logic into Two Functions**

#### `calculate_kelly_bet_size()` - For INITIATING bets
- Used when Player 1 bets first
- Used when Player 2 bets after Player 1 checks
- **Requirement**: Only bet with p > 0.5 (positive edge)
- **Formula**: `optimal_bet = (p * bankroll * pot) / (pot + q * bankroll)`

#### `calculate_kelly_call()` - For CALLING bets (NEW!)
- Used when Player 2 responds to Player 1's bet
- Used when Player 1 responds to Player 2's bet
- **Can call with p < 0.5 if pot odds justify it!**
- **Formula**: `kelly_fraction = (p * pot_odds - q) / pot_odds`
  - Where `pot_odds = total_pot_we_can_win / amount_we_must_call`

### 2. **Key Difference: Pot Odds Matter for Calling**

#### Example: Why you might call with p = 0.35
```
Pot = $2 (antes)
Player 1 bets $10
Total pot if you call = $2 + $10 + $10 = $22

Pot odds = $22 / $10 = 2.2:1
Break-even probability = 1 / (1 + 2.2) = 31.25%

If your p_win = 35% > 31.25% → YOU SHOULD CALL!
Even though 35% < 50%, the pot odds make it profitable.
```

### 3. **Fixed Pot Double-Counting Bug**

**Before**: 
```python
pot += p1_amount  # Pot now includes P1's bet
kelly_decision_player2_response(..., pot, p1_amount, ...)
# Inside function: pot_including_bet = pot + player1_bet
# BUG: P1's bet counted twice!
```

**After**:
```python
pot += p1_amount
pot_before_p1_bet = pot - p1_amount  # Just the antes
kelly_decision_player2_response(..., pot_before_p1_bet, p1_amount, ...)
# Inside function: pot_if_we_call = pot + player1_bet + player1_bet
# CORRECT: Total pot calculated properly
```

## Mathematical Correctness

### Initiating Bet (p must be > 0.5):
- You're creating odds for opponent
- Need edge to make betting profitable
- Kelly says don't bet with negative edge

### Calling Bet (p can be < 0.5):
- You're getting odds from opponent
- Only need p > break-even threshold
- Break-even = call_amount / (call_amount + pot_to_win)

### Example Scenarios:

#### Scenario 1: Aggressive Player 1 with slight edge
```
p_win = 0.52 (52% to win)
Bankroll = $500
Pot = $2

Kelly bet = (0.52 * 500 * 2) / (2 + 0.48 * 500) = 520 / 242 = $2.15
Full Kelly says bet $2.15
```

#### Scenario 2: Conservative Player 2 facing large bet
```
p_win = 0.40 (40% to win - usually fold!)
P1 bet = $20
Pot before P1 bet = $2
Total pot if call = $2 + $20 + $20 = $42

Pot odds = $42 / $20 = 2.1:1
Break-even = 1/(1+2.1) = 32.26%

Since 40% > 32.26%, CALL!
Kelly fraction = (0.40 * 2.1 - 0.60) / 2.1 = 0.24 / 2.1 = 0.114
Max call = 0.114 * $500 = $57
Since $57 > $20 (call amount), CALL is correct!
```

## Expected Impact on Results

### More Realistic Poker:
- Players will call more often when getting good pot odds
- Conservative players won't auto-fold to large bets if odds are good
- Aggressive large bets will get called more often when appropriate

### Potential Changes:
1. **Conservative strategy less dominant**: Can't just fold way to victory
2. **Aggressive strategy more viable**: Large bets create calling opportunities
3. **More showdowns**: Proper pot odds lead to more calls
4. **Reduced P1 advantage**: Bug fix eliminates unfair fold frequency

## How to Verify

Run test scenarios:
```python
# Test 1: Should call with p=0.40 when pot odds are 3:1
should_call, kelly_frac, max_call = calculate_kelly_call(
    p_win=0.40, bankroll=500, pot_size=32, call_amount=10, kelly_multiplier=1.0)
# Expected: should_call=True (need 25%, have 40%)

# Test 2: Should fold with p=0.20 when pot odds are 2:1  
should_call, kelly_frac, max_call = calculate_kelly_call(
    p_win=0.20, bankroll=500, pot_size=20, call_amount=10, kelly_multiplier=1.0)
# Expected: should_call=False (need 33%, have 20%)
```

## Parameters Used

- **Kelly Multiplier**: 1.0 (Full Kelly)
- **Starting Bankroll**: $500 per player
- **Ante**: $1 per player
- **Style Multipliers**: 
  - Accurate: 1.0x
  - Aggressive: 1.5x
  - Conservative: 0.5x

## Summary

This implementation now uses **theoretically correct Kelly criterion**:
- Initiating bets: Requires edge (p > 0.5)
- Calling bets: Considers pot odds (can call with p < 0.5 if odds are good)
- No artificial restrictions
- No double-counting bugs

The results will reflect true Kelly-optimal play without any artificial biases.
