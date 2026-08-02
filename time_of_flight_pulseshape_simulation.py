
import numpy as np
import matplotlib.pyplot as plt

# --- Constants (SI units) ---
h = 6.62607015e-34        # Planck constant [J s]
m_n = 1.674927498e-27     # neutron mass [kg]
kB = 1.380649e-23  # Boltzmann constant [J/K]
# --- Simulation parameters ---
N = 5000_000                # number of neutrons
L_list = [8.3, 15.88, 17.4, 24.77] # monitor distances on ZOOM 8m [m]
T=20 #[K]
# Source wavelength distribution: log-normal to mimic cold/thermal tail
# Median ~ 3 Å, with moderate skew
lambda_median_A = 3.0
sigma_ln = 0.01  # shape parameter of log-normal similiar to ZOOM spectrum efficiency corrected monitor 4
'''
#monochromatic beam
lambda_median_A = 10.0
sigma_ln = 0.01
'''
mu_ln = np.log(lambda_median_A)  # location parameter so median ~ exp(mu)

# Emission-time width (moderator pulse) [s]; grows with wavelength (cold neutrons broader)
# sigma_t(λ) = a + b * λ(Å)

a_us = 100  # base width at very short wavelength [µs]
b_us_per_A = 15.0  # additional width per Å [µs/Å]

def sample_source(N):   
    '''
    #uncomment the next 4 lines for Maxwell Boltzmann spectrum
    #shape = 1.5
    #scale = kB * T
    #E = np.random.gamma(shape=shape, scale=scale, size=N)  # energy in Joules
    #lam_A=h/np.sqrt(m_n*E)*1e10
    '''
    # sample wavelengths in Å from log-normal for single wavelength
    lam_A = np.random.lognormal(mean=mu_ln, sigma=sigma_ln, size=N)
    #truncated to [0.5, 12] Å
    lam_A = np.clip(lam_A,0.5, 15.0)
    # emission-time jitter t_em ~ Normal(0, sigma_t(λ))
    sigma_t_us = ( b_us_per_A * lam_A)
    
    #t_em_s = np.random.lognormal(mean=0.0, sigma=sigma_t_us, size=N)
    t_em_s =np.random.normal(loc=a_us* lam_A*1e-6, scale=sigma_t_us*1e-6, size=N) 
    return lam_A, t_em_s

lam_A, t_em_s = sample_source(N)

# True source distribution for reference (no time jitter)
lam_true_A = lam_A.copy()

# Prepare plots
plt.figure(figsize=(12, 9))

# Subplot 1: Arrival-time distributions (TOF) at different distances
ax1 = plt.subplot(2,1,1)
for L in L_list:
    v = h / (m_n * (lam_true_A*1e-10))  # velocity for each neutron [m/s]
    t_toF_s = L / v
    t_arr_s = t_em_s + t_toF_s 
    # Histogram in microseconds
    t_us = t_arr_s * 1e6
    # Use common binning across distances
    bins = np.linspace(0, 100_000, 501)  # 0 .. 40 ms
    counts, edges = np.histogram(t_us, bins=bins)
    centers = 0.5*(edges[1:]+edges[:-1])
    ax1.plot(centers, counts, label=f"L = {L:.0f} m")
    
    np.savetxt(
        f"spectrum_L{L:.2f}.txt",
        np.column_stack([centers, counts]),
        fmt=["%.3f", "%d"],
        comments="" )

ax1.set_title("Time-of-Flight pulse broadening vs. distance")
ax1.set_xlabel("Arrival time t [µs]")
ax1.set_ylabel("Counts (arb. units)")
ax1.set_xlim(0, 100_000)
ax1.set_yscale('log')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Subplot 2: Reconstructed wavelength spectra at different distances
ax2 = plt.subplot(2,1,2)
lam_bins = np.linspace(1, 20.0, 200)
# Plot the source distribution (ground truth)
counts_true, edges_true = np.histogram(lam_true_A, bins=lam_bins)
ax2.plot(0.5*(edges_true[1:]+edges_true[:-1]), counts_true, 'k--', label='Source spectrum (true)')

for L in L_list:
    v = h / (m_n * (lam_true_A*1e-10))
    t_toF_s = L / v
    t_arr_s = t_em_s + t_toF_s
    # Convert measured TOF back to wavelength using instrument distance L
    lam_meas_A = (h * t_arr_s) / (m_n * L) / 1e-10
    counts, edges = np.histogram(lam_meas_A, bins=lam_bins)
    centers = 0.5*(edges[1:]+edges[:-1])
    ax2.plot(centers, counts, label=f"L = {L:.0f} m")

ax2.set_title("Measured wavelength spectrum after TOF conversion")
ax2.set_xlabel("Measured wavelength λ [Å]")
ax2.set_ylabel("Counts (arb. units)")
ax2.set_yscale('log')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()

# Quantify pulse width (std) in time domain
widths = {}
for L in L_list:
    v = h / (m_n * (lam_true_A*1e-10))
    t_toF_s = L / v
    t_arr_s = t_em_s + t_toF_s
    widths[L] = {
        'mean_us': float(np.mean(t_arr_s)*1e6),
        'std_us': float(np.std(t_arr_s)*1e6)
    }

widths
