#!/usr/bin/env python3
"""Deterministic mathematical diagnostics for UCF-DRP v3.2.

These checks are original protocol counterchecks, not replications of any paper,
certified interval computations, empirical discoveries, or DBE promotions.
Dependencies: Python 3, mpmath, scipy, sympy. No network or external writes.
Run: python protocol_diagnostics.py --output protocol_diagnostics_results.json
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import math
import platform
from pathlib import Path
import mpmath as mp
import scipy
from scipy.stats import beta, binom, norm
import sympy as sp

mp.mp.dps = 60

def decimal(value, digits=35):
    return mp.nstr(value, digits)

def wilson_interval(successes, n, confidence=0.95):
    z = norm.ppf((1 + confidence) / 2)
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return [max(0.0, center-half), min(1.0, center+half)]

def main():
    eps = mp.mpf('0.001')
    root = mp.findroot(lambda q: q*mp.log(q/eps)+(1-q)*mp.log(1-q),
                       (mp.mpf('0.002'), mp.mpf('0.004')))
    q = mp.mpf('0.002')
    truthful_score = q*mp.log(q)+(1-q)*mp.log(1-q)
    endpoint_score_floor = q*mp.log(eps)  # log(max(0, eps)); log(max(1,eps))=0
    endpoint_probability_clip = q*mp.log(eps)+(1-q)*mp.log(1-eps)
    d, a = sp.symbols('d a', positive=True)
    bridge_second = sp.simplify(sp.diff(-d*sp.exp(-a*d*d), d, 2))
    gap = sp.symbols('gap', real=True)  # gap = l - l0
    nonregression = sp.reduce_inequalities(gap+2*sp.Max(0, gap) <= 0, gap)
    p = 0.001
    expected_50_n = math.ceil(50/p)
    lo, hi = expected_50_n, 2*expected_50_n
    while binom.sf(49, hi, p) < 0.95:
        hi *= 2
    while lo < hi:
        mid=(lo+hi)//2
        if binom.sf(49, mid, p) >= 0.95:
            hi=mid
        else:
            lo=mid+1
    # A local e-process can fail at a stopping time that sees another stream
    # revealing its next outcome. Exact enumeration of four equiprobable cases.
    cases=[]
    for y1, y2 in itertools.product([-1, 1], repeat=2):
        stop=2 if y2==1 else 1
        wealth=(1+y1/2)*((1+y2/2) if stop==2 else 1)
        cases.append({'y1':y1,'y2':y2,'stop':stop,'wealth':wealth})
    stopped_mean=sum(c['wealth'] for c in cases)/4
    output={
      'schema_version':'1.0',
      'purpose':'Mathematical protocol diagnostics; not research benchmarks or scientific promotions.',
      'epistemic_status':'Numerically and symbolically checked; no interval certification or theorem-kernel proof.',
      'environment':{'python':platform.python_version(),'mpmath':mp.__version__,
                     'scipy':scipy.__version__,'sympy':sp.__version__},
      'log_clipping':{
        'epsilon':decimal(eps),'positive_root_score_floor_boundary':decimal(root),
        'e_times_epsilon':decimal(mp.e*eps),
        'relative_error_e_epsilon':decimal((mp.e*eps-root)/root),
        'root_residual':decimal(root*mp.log(root/eps)+(1-root)*mp.log(1-root)),
        'example_true_probability':decimal(q),
        'truth_minus_endpoint_score_floor':decimal(truthful_score-endpoint_score_floor),
        'truth_minus_endpoint_probability_clipping':decimal(truthful_score-endpoint_probability_clip),
        'interpretation':'A score floor can prefer endpoint report 0 at q=.002; scalar probability clipping to [.001,.999] does not in this example. These are different scoring implementations.'},
      'brier_normalization':{
        'classes':4,'uniform_prediction':[.25]*4,'one_hot_target':[1,0,0,0],
        'sum_over_classes':sum((v-y)**2 for v,y in zip([.25]*4,[1,0,0,0])),
        'mean_over_classes':sum((v-y)**2 for v,y in zip([.25]*4,[1,0,0,0]))/4,
        'interpretation':'.1875 is class-mean Brier, whereas the protocol formula defines class-sum Brier=.75.'},
      'binomial_intervals':{
        'events':0,'trials':1000,
        'clopper_pearson_one_sided_95_upper':float(1-mp.power(mp.mpf('.05'),mp.mpf(1)/1000)),
        'clopper_pearson_two_sided_95_interval':[0.0,float(beta.ppf(.975,1,1000))],
        'wilson_two_sided_95_interval':wilson_interval(0,1000),
        'interpretation':'Wilson is a score interval, not an exact binomial interval. One-sided and two-sided intervals have different confidence targets.'},
      'effective_sample_size':{
        'N':100,'equal_variance_equal_weight_pair_correlation':.1,
        'mean_variance_based_effective_N':100/(1+99*.1),
        'kish_weight_effective_N_with_equal_weights':100,
        'interpretation':'The design-effect expression incorporates correlation; conventional Kish weight ESS only reflects unequal weights. Neither is a universal knowledge-diversity metric.'},
      'failure_count_floor':{
        'error_probability':p,'retention':1.0,'target_failures':50,
        'n_for_expected_50':expected_50_n,
        'probability_at_least_50_at_that_n':float(binom.sf(49,expected_50_n,p)),
        'smallest_n_for_95_percent_assurance_at_fixed_p':lo,
        'assurance_at_that_n':float(binom.sf(49,lo,p)),
        'interpretation':'A mean of 50 failures is not a 95% guarantee of 50 observed failures; the assurance calculation itself assumes fixed known p and independent Bernoulli trials.'},
      'bridge_concavity':{
        'kernel':'-d exp(-a d^2), a>0, d>=0',
        'second_derivative':str(bridge_second),
        'second_derivative_at_a1_d0_5':float(bridge_second.subs({a:1,d:sp.Rational(1,2)})),
        'second_derivative_at_a1_d2':float(bridge_second.subs({a:1,d:2})),
        'interpretation':'Curvature changes sign. The displayed bridge component is not globally concave in distance; other unspecified terms cannot establish universal concavity.'},
      'nonregression_penalty':{
        'inequality':'l + 2 max(0,l-l0) <= l0',
        'symbolic_reduction':str(nonregression),
        'interpretation':'This is equivalent to l<=l0; the penalty cannot establish OOD nonregression without measurement or a bound.'},
      'global_filtration_counterexample':{
        'source':'Wang, Dandapanthula and Ramdas, arXiv:2502.08539; exact-enumeration diagnostic of a lookahead stopping construction.',
        'local_wealth':'product_{i<=t}(1+Y_i/2), iid symmetric signs',
        'global_information':'A second stream reveals Y_2 at time 1.',
        'stopping_rule':'tau=2 if Y_2=1 else 1','cases':cases,
        'expected_stopped_wealth':stopped_mean,
        'interpretation':'Expectation 1.25 violates the e-value condition <=1. Local anytime validity is insufficient for a globally informed stopping rule.'},
      'unconstrained_boost_counterexample':{
        'alpha':.05,'previous_wealth':1,'null_likelihood_ratio':1,'chosen_boost':2,
        'truncated_factor':min(2,1/.05),
        'interpretation':'An arbitrary boost doubles null expected wealth. The boosted-SPRT conditional expected-factor inequality is essential.'},
      'queue_boundary':{
        'period':1,'tA':.2,'escalation_fraction':.05,'tB':10,'lanes':1,
        'mean_load_test':max(.2,.05*10)<=1,
        'one_escalation_service_time_in_periods':10,
        'interpretation':'Passing the average-load inequality alone cannot guarantee one-period deadlines or zero backlog under bursts.'},
      'independent_engine_comparison':{
        'engine':'Wolfram Language evaluator, outputs captured in deep1_3.json and deep6_0.json',
        'agreement':'Displayed qcrit, e-epsilon approximation, score contrasts, 50-failure probability, and symbolic curvature agree to the reported digits.',
        'scope':'Independent arithmetic implementation only; not a proof of the papers or of any deployed pipeline.'}
    }
    # These assertions validate the substantive direction reversals/counterexamples.
    assert truthful_score-endpoint_score_floor < 0
    assert truthful_score-endpoint_probability_clip > 0
    assert abs(float(root)-0.0027145914803514063) < 1e-17
    assert output['brier_normalization']['sum_over_classes'] == .75
    assert output['brier_normalization']['mean_over_classes'] == .1875
    assert .51 < output['failure_count_floor']['probability_at_least_50_at_that_n'] < .53
    assert stopped_mean == 1.25
    assert output['bridge_concavity']['second_derivative_at_a1_d0_5'] > 0
    assert output['bridge_concavity']['second_derivative_at_a1_d2'] < 0
    output['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return output

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    result=main()
    rendered=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if args.output:
        args.output.write_text(rendered)
        print(json.dumps({'saved':str(args.output),'checks':11,'status':'completed'}))
    else:
        print(rendered)
