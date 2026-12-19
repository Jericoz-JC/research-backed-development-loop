//! Exact sum of pairwise distances for immutable, bounded u16 sample blocks.
//! Compile with rustc. No external dependencies. See plan.md for the design.
use std::hint::black_box;
use std::time::Instant;

const BINS: usize = 1 << 16;
const LIMIT: usize = 1 << 16;
type Method = fn(&[u16]) -> u64;

fn gaps(xs: &[u16]) -> u64 {
    assert!(xs.len() <= LIMIT);
    let mut sorted = xs.to_vec();
    sorted.sort_unstable();
    let n = sorted.len() as u64;
    sorted.windows(2).enumerate().map(|(i, w)| {
        let left = i as u64 + 1;
        left * (n - left) * u64::from(w[1] - w[0])
    }).sum()
}

fn histogram(xs: &[u16]) -> u64 {
    assert!(xs.len() <= LIMIT);
    let n = xs.len() as u64;
    let mut counts = vec![0u32; BINS];
    for &x in xs {
        counts[usize::from(x)] += 1;
    }
    let mut left = 0u64;
    let mut total = 0u64;
    for &count in &counts[..BINS - 1] {
        left += u64::from(count);
        total += left * (n - left);
    }
    total
}

// Deliberately narrow control. Only the final reduction wraps.
fn narrow_total(xs: &[u16]) -> u64 {
    let mut sorted = xs.to_vec();
    sorted.sort_unstable();
    let n = sorted.len() as u64;
    let mut acc = 0u32;
    for (i, w) in sorted.windows(2).enumerate() {
        let left = i as u64 + 1;
        let term = left * (n - left) * u64::from(w[1] - w[0]);
        acc = acc.wrapping_add(term as u32);
    }
    u64::from(acc)
}

fn quadratic(xs: &[u16]) -> u64 {
    let mut total = 0;
    for (i, x) in xs.iter().enumerate() {
        for &y in &xs[..i] {
            total += u64::from(x.abs_diff(y));
        }
    }
    total
}

// Each sorted value contributes its distance to every earlier observation.
fn prefix(xs: &[u16]) -> u64 {
    let mut sorted = xs.to_vec();
    sorted.sort_unstable();
    let (mut sum, mut total) = (0u128, 0u128);
    for (i, &x) in sorted.iter().enumerate() {
        total += i as u128 * u128::from(x) - sum;
        sum += u128::from(x);
    }
    u64::try_from(total).unwrap()
}

fn check(xs: &[u16]) -> u64 {
    let expected = quadratic(xs);
    assert_eq!(prefix(xs), expected);
    assert_eq!(gaps(xs), expected);
    assert_eq!(histogram(xs), expected);
    expected
}

fn readings(state: &mut u64, n: usize) -> Vec<u16> {
    (0..n).map(|_| {
        *state = state.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        (*state >> 48) as u16
    }).collect()
}

fn verify() {
    let alphabet = [0, 1, 32768, u16::MAX];
    let mut checked = 0;
    for n in 0..=5 {
        for mut index in 0..4usize.pow(n) {
            let xs: Vec<_> = (0..n).map(|_| {
                let x = alphabet[index % 4];
                index /= 4;
                x
            }).collect();
            check(&xs);
            checked += 1;
        }
    }
    let mut edge = vec![0; 256];
    edge.resize(512, u16::MAX);
    let before = check(&edge);
    assert_eq!(narrow_total(&edge), before);
    edge.push(u16::MAX);
    let after = check(&edge);
    assert_eq!(after, 256 * 257 * 65535);
    assert_ne!(narrow_total(&edge), after);
    let all_same = vec![u16::MAX; LIMIT];
    assert_eq!(gaps(&all_same), 0);
    assert_eq!(histogram(&all_same), 0);
    let mut extremes = vec![0; LIMIT / 2];
    extremes.resize(LIMIT, u16::MAX);
    let expected = 32768u64 * 32768 * 65535;
    assert_eq!(gaps(&extremes), expected);
    assert_eq!(histogram(&extremes), expected);
    eprintln!("{checked} small blocks and four boundary blocks passed");
    eprintln!("512 extremes: {before}. 513: {after}, narrow: {}", narrow_total(&edge));
}

fn batch(f: Method, xs: &[u16], reps: usize, expected: u64) -> u128 {
    let start = Instant::now();
    let mut sum = 0;
    for _ in 0..reps {
        sum += black_box(f(black_box(xs)));
    }
    let ns = start.elapsed().as_nanos();
    assert_eq!(sum, expected * reps as u64);
    assert!(ns > 0);
    ns
}

fn measure(seed: u64, label: &str, xs: &[u16], reps: usize) {
    let reference = prefix(xs);
    if xs.len() <= 512 {
        assert_eq!(quadratic(xs), reference);
    }
    assert_eq!(gaps(xs), reference);
    assert_eq!(histogram(xs), reference);
    for pair in 0..16 {
        let (order, a, b) = if pair % 2 == 0 {
            let a = batch(gaps, xs, reps, reference);
            ("AB", a, batch(histogram, xs, reps, reference))
        } else {
            let b = batch(histogram, xs, reps, reference);
            ("BA", batch(gaps, xs, reps, reference), b)
        };
        println!("{seed}/{label},{pair},{order},{a},{b}");
    }
}

fn main() {
    verify();
    if std::env::args().nth(1).as_deref() == Some("--check") {
        return;
    }
    println!("stratum,pair,order,baseline,candidate");
    for seed in [731, 1907] {
        let mut state = seed;
        let small = readings(&mut state, 256);
        let wide = readings(&mut state, LIMIT);
        let narrow: Vec<_> = readings(&mut state, LIMIT).into_iter().map(|x| x & 255).collect();
        let mut ordered = wide.clone();
        ordered.sort_unstable();
        measure(seed, "small", &small, 128);
        measure(seed, "wide", &wide, 4);
        measure(seed, "narrow", &narrow, 4);
        measure(seed, "ordered", &ordered, 4);
    }
}
