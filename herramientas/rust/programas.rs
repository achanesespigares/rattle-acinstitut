// Los programas propios del libro escritos en Rust corriente, para comprobar sus resultados.
// rustc programas.rs && ./programas
fn double(n: u8) -> u8 { n + n }
fn max(x: u8, y: u8) -> u8 { if x < y { y } else { x } }
fn middle_mal(low: u8, high: u8) -> u8 { (low + high) / 2 }
fn middle(low: u8, high: u8) -> u8 { let half = (high - low) / 2; low + half }
fn add_one(n: &mut u8) { *n += 1; }
fn count_above(readings: &[u32], limit: u32) -> usize {
    let mut count = 0;
    for &x in readings { if x > limit { count += 1; } }
    count
}
fn small(items: &[u32], limit: u32) -> Vec<u32> {
    let mut kept = Vec::new();
    for &x in items { if x < limit { kept.push(x); } }
    kept
}
fn largest(items: &[u32]) -> u32 {
    let mut best = 0;
    for &x in items { if best < x { best = x; } }
    best
}
fn total(items: &[u8]) -> u32 { let mut sum: u32 = 0; for &x in items { sum += x as u32; } sum }
fn search(items: &[u32], key: u32) -> Option<usize> {
    let mut low = 0;
    let mut high = items.len();
    while low < high {
        let mid = low + (high - low) / 2;
        if items[mid] == key { return Some(mid); }
        if items[mid] < key { low = mid + 1; } else { high = mid; }
    }
    None
}
struct Ticket(u8);
fn main() {
    assert_eq!(double(21), 42);
    assert_eq!(max(3, 7), 7);
    // todas las entradas permitidas de `middle`
    for low in 0..=255u8 { for high in 0..=255u8 { if low < high { let r = middle(low, high); assert!(low <= r && r < high); } } }
    let mut a = 6; add_one(&mut a); add_one(&mut a); assert_eq!(a, 8);
    assert_eq!(count_above(&[3, 8, 5, 9], 5), 2);
    assert_eq!(small(&[3, 8, 1, 9], 5), vec![3, 1]);
    assert_eq!(largest(&[3, 8, 5, 9]), 9);
    assert_eq!(total(&[10, 20, 12]), 42);
    let items = [2, 5, 8, 12, 16, 23, 38];
    for (i, k) in items.iter().enumerate() { assert_eq!(search(&items, *k), Some(i)); }
    for k in [0, 3, 13, 40] { assert_eq!(search(&items, k), None); }
    let Ticket(number) = Ticket(7); assert_eq!(number, 7);
    println!("todo coincide");
    let args: Vec<u8> = std::env::args().skip(1).map(|s| s.parse().unwrap()).collect();
    if args.len() == 2 { println!("middle_mal = {}", middle_mal(args[0], args[1])); }
}
