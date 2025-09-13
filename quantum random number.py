import cirq
import time
from typing import List, Optional
import numpy as np

def quantum_random_bits(
    num_bits: int = 8,
    use_real_quantum: bool = False
) -> int:
    """
    Generate random bits using quantum mechanics.
    
    Args:
        num_bits: Number of random bits to generate (1-32 recommended)
        use_real_quantum: If True, use real quantum hardware (requires Google Cloud setup)
    
    Returns:
        Integer formed from random bits
    """
    # Validate input
    if not (1 <= num_bits <= 32):
        raise ValueError("Number of bits must be between 1 and 32")
    
    # Create quantum circuit
    qubits = cirq.LineQubit.range(num_bits)
    circuit = cirq.Circuit()
    
    # Put all qubits in superposition
    circuit.append(cirq.H(q) for q in qubits)
    
    # Measure all qubits
    circuit.append(cirq.measure(*qubits, key='result'))
    
    # Run on appropriate backend
    if use_real_quantum:
        try:
            return _run_on_real_quantum(circuit, num_bits)
        except Exception as e:
            print(f"⚠️  Real quantum hardware failed: {str(e)}")
            print("Falling back to quantum simulator (not true quantum randomness)")
            return _run_on_simulator(circuit, num_bits)
    else:
        return _run_on_simulator(circuit, num_bits)

def _run_on_simulator(circuit: cirq.Circuit, num_bits: int) -> int:
    """Run circuit on local simulator (uses classical RNG for measurement)"""
    print("🔮 Running on quantum simulator (classical randomness)")
    simulator = cirq.Simulator()
    result = simulator.run(circuit, repetitions=1)
    bitstring = ''.join(str(b) for b in result.measurements['result'][0])
    return int(bitstring, 2)

def _run_on_real_quantum(circuit: cirq.Circuit, num_bits: int) -> int:
    """Run circuit on Google's real quantum processor"""
    from cirq_google import get_engine, SycamoreTargetGateset  # CORRECTED IMPORT
    
    print("🔬 Connecting to Google Quantum AI hardware...")
    
    # Get available quantum processors
    engine = get_engine()
    processors = list(engine.list_processors())
    
    if not processors:
        raise RuntimeError("No quantum processors available")
    
    # Select first operational processor
    processor_id = processors[0].processor_id
    print(f"  Using quantum processor: {processor_id}")
    
    # CORRECTED: Use proper target gateset
    gateset = SycamoreTargetGateset()
    
    # Transpile for hardware
    compiled_circuit = cirq.optimize_for_target_gateset(
        circuit,
        gateset=gateset,
        context=cirq.TransformerContext(deep=True)
    )
    
    # Run on quantum hardware
    start_time = time.time()
    job = engine.run(
        program=compiled_circuit,
        processor_id=processor_id,
        repetitions=1
    )
    
    print(f"  Job submitted. Waiting for results... (ETA: 2-10 min)")
    result = job.results()[0]
    print(f"  ✅ Quantum job completed in {time.time() - start_time:.1f}s")
    
    # Extract random bits
    bitstring = ''.join(str(int(b)) for b in result.measurements['result'][0])
    return int(bitstring, 2)

if __name__ == "__main__":
    print("="*60)
    print(" GOOGLE QUANTUM RANDOM NUMBER GENERATOR (CIRQ IMPLEMENTATION)")
    print("="*60)
    
    # Configuration - set to True for real quantum hardware
    USE_REAL_QUANTUM = False  # Change to True after setup
    
    try:
        # Generate 16-bit random number
        print(f"\nGenerating {'REAL' if USE_REAL_QUANTUM else 'SIMULATED'} quantum random number...")
        random_number = quantum_random_bits(num_bits=16, use_real_quantum=USE_REAL_QUANTUM)
        
        print(f"\n{'='*20} RESULTS {'='*20}")
        print(f"Random bits: {random_number:016b}")
        print(f"Decimal value: {random_number}")
        print(f"Range: 0 to {2**16 - 1}")
        print("="*50)
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nTO USE REAL QUANTUM HARDWARE:")
        print("1. Install required packages:")
        print("   pip install cirq-google google-auth")
        print("2. Set up Google Cloud account with Quantum Engine API enabled")
        print("3. Authenticate with:")
        print("   gcloud auth application-default login")
        print("4. Enable billing for your project")
        print("\nNote: Real quantum hardware access requires Google Cloud credits")
        print("   (Free tier available for new accounts)")
