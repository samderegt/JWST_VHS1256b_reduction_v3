import numpy as np

####################################################################################
# Files and physical parameters
####################################################################################

prefix = 'all_gratings_eqchem_ret_39'
prefix = f'./retrieval_outputs/{prefix}/test_'

config_data = dict(
    g140h_1 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_140h_1_10_02_2026.dat', 'grating':'G140H', 'min_SNR':3}), 
    g140h_2 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_140h_2_10_02_2026.dat', 'grating':'G140H', 'min_SNR':3}), 
    g235h_1 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_235h_1_10_02_2026.dat', 'grating':'G235H', 'min_SNR':3}), 
    g235h_2 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_235h_2_10_02_2026.dat', 'grating':'G235H', 'min_SNR':3}), 
    g395h_1 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_395h_1_10_02_2026.dat', 'grating':'G395H', 'min_SNR':3}), 
    g395h_2 = dict(instrument='JWST', kwargs={'file':'./data/nirspec_395h_2_10_02_2026.dat', 'grating':'G395H', 'min_SNR':3}), 
)
for key in list(config_data.keys()):
    config_data[f'{key}_clr'] = config_data[key].copy()
    config_data[f'{key}_cld'] = config_data[key].copy()
    del config_data[key]

model_settings_linked = {
    'g140h_2_clr': ('g140h_1_clr'), 
    'g235h_2_clr': ('g235h_1_clr'), 
    'g395h_2_clr': ('g395h_1_clr'), 

    'g140h_2_cld': ('g140h_1_cld'),
    'g235h_1_cld': ('g140h_1_cld'),
    'g235h_2_cld': ('g235h_1_cld','g140h_1_cld'),
    'g395h_1_cld': ('g140h_1_cld'),
    'g395h_2_cld': ('g395h_1_cld','g140h_1_cld'),
}
model_settings_to_sum = [
    ('g140h_1_clr','g140h_1_cld'), ('g140h_2_clr','g140h_2_cld'), 
    ('g235h_1_clr','g235h_1_cld'), ('g235h_2_clr','g235h_2_cld'), 
    ('g395h_1_clr','g395h_1_cld'), ('g395h_2_clr','g395h_2_cld'), 
]

####################################################################################
# Model parameters
####################################################################################

# Define the priors of the parameters
free_params = {
    # Covariance parameters
    'g140h_1_clr': {'b': ['U', (0.0,1.0), r'$b_{140}$'], 'delta_coverage_fraction': ['G', (0.0,0.1), r'$\Delta CF_{140}$']}, 
    'g235h_1_clr': {'b': ['U', (0.0,1.0), r'$b_{235}$'], 'delta_coverage_fraction': ['G', (0.0,0.1), r'$\Delta CF_{235}$']}, 
    'g395h_1_clr': {'b': ['U', (0.0,1.0), r'$b_{395}$']}, 

    # General properties
    'M_p': ['U', (10.,20.), r'$\mathrm{M_p}$'],
    'R_p': ['U', (1.0,1.7), r'$\mathrm{R_p}$'], 
    'rv':  ['U', (-10.0,0.0), r'$v_\mathrm{rad}$'], 

    # Chemistry
    'alpha_C':     ['G', (0.0,0.2), '[C/H]'], 
    'alpha_O':     ['G', (0.0,0.2), '[O/H]'], 
    'alpha_N':     ['G', (0.0,0.2), '[N/H]'], 
    'alpha_S':     ['G', (0.0,0.2), '[S/H]'], 
    'alpha_F':     ['G', (0.0,0.2), '[F/H]'], 
    'alpha_K+Na':  ['G', (0.0,0.2), '[(K+Na)/H]'], 
    'alpha_Cr+Fe': ['G', (0.0,0.2), '[(Cr+Fe)/H]'], 

    'log_Kzz_lower': ['U', (3.0,14.0), r'$\log\ K_\mathrm{zz,l}$'],
    'log_Kzz_upper': ['U', (3.0,14.0), r'$\log\ K_\mathrm{zz,u}$'],
    'log_P_Kzz_transition': ['U', (-4.0,2.0), r'$\log\ P_\mathrm{transition}$'],

    'log_13CO_ratio': ['U', (1.0,4.0), r'$\log\ \mathrm{^{12}/^{13}CO}$'], 
    'log_C18O_ratio': ['U', (2.0,5.0), r'$\log\ \mathrm{C^{16}/^{18}O}$'], 
    'log_C17O_ratio': ['U', (2.0,5.0), r'$\log\ \mathrm{C^{16}/^{17}O}$'], 

    'log_12/13C_ratio': ['U', (1.0,4.0), r'$\log\ \mathrm{^{12}/^{13}C}$'], 
    'log_16/18O_ratio': ['U', (2.0,5.0), r'$\log\ \mathrm{^{16}/^{18}O}$'], 
    'log_16/17O_ratio': ['U', (2.0,5.0), r'$\log\ \mathrm{^{16}/^{17}O}$'], 
    'log_H/D_ratio':    ['U', (3.0,7.0), r'$\log\ \mathrm{H/D}$'],

    # Clouds
    'omega':               ['U', (0.0,1.0), r'$\omega_0$'], 
    'log_opa_base_gray_0': ['U', (-6.0,3.0), r'$\log\ \kappa_{\mathrm{cl,0}}$'], 
    'log_P_base_gray_0':   ['U', (-2.0,1.5), r'$\log\ P_{\mathrm{cl,0}}$'], 
    'f_sed_gray_0':        ['U', (0.0,10.0), r'$f_\mathrm{sed,0}$'], 
    'cloud_slope_0':       ['G', (0.0,0.5), r'$s_\mathrm{cl,0}$'],

    'g140h_1_cld': {
        'omega':               ['U', (0.0,1.0), r'$\omega_1$'], 
        'log_opa_base_gray_1': ['U', (-6.0,3.0), r'$\log\ \kappa_{\mathrm{cl,1}}$'], 
        'log_P_base_gray_1':   ['U', (-2.0,1.5), r'$\log\ P_{\mathrm{cl,1}}$'], 
        'f_sed_gray_1':        ['U', (0.0,10.0), r'$f_\mathrm{sed,1}$'], 
        'cloud_slope_1':       ['G', (0.0,0.5), r'$s_\mathrm{cl,1}$'],
    },
    'coverage_fraction': ['U', (0.0,1.0), r'$CF_{395}$'], 

    # PT profile
    'dlnT_dlnP_0': ['TG', (0.15,0.01,-5,+5), r'$\nabla_0$'], 
    'dlnT_dlnP_1': ['TG', (0.18,0.04,-5,+5), r'$\nabla_1$'], 
    'dlnT_dlnP_2': ['TG', (0.21,0.05,-5,+5), r'$\nabla_2$'], 
    'dlnT_dlnP_3': ['TG', (0.16,0.06,-5,+5), r'$\nabla_3$'], 
    'dlnT_dlnP_4': ['G', (0.08,0.025), r'$\nabla_4$'], 
    'dlnT_dlnP_5': ['G', (0.06,0.02), r'$\nabla_5$'], 
    'dlnT_dlnP_6': ['G', (0.0,0.02), r'$\nabla_6$'], 
    'T_base':      ['U', (1800.,2500.), r'$T_\mathrm{base}$'], 
}

# Constants to use if prior is not given
constant_params = {
    # General properties
    'parallax': 47.2733, # +/- 0.4731 mas (Gaia EDR3)

    'vsini': 8.7,        # +/- 0.1 (Poon et al. 2024)
    'epsilon_limb': 0.6, # Limb-darkening

    'log_P_knots': np.array([-4.,-3.,-2.,-1.,0.,1.,2.]), 
    'log_P_base': 1.0, 
    '[M/H]': 0.0, 
}

####################################################################################
# Physical model keyword-arguments
####################################################################################

pressure = 10**np.concatenate((
    np.linspace(-4,-3,num=4,endpoint=False),
    np.linspace(-3,-2,num=5,endpoint=False),
    np.linspace(-2,0,num=12,endpoint=False),
    np.linspace(0,1,num=5,endpoint=False),
    np.linspace(1,2,num=5,endpoint=True)
))
PT_kwargs = dict(
    shared_between_m_set = True,
    PT_mode = 'free_gradient', n_knots = 6, interp_mode = 'linear',    
    pressure = pressure,
)

line_species_g140h_1 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', 

    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
    
    '56Fe-1H__MoLLIST', 
    '52Cr-1H__MoLLIST',

    '39K__Kurucz', 
    '23Na__Kurucz', 
]
line_species_g140h_1_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', 
    '12C-1H4__MM', 
    
    '1H2-32S__AYT2', 
    
    '39K__Kurucz', 
    '23Na__Kurucz', 
]

line_species_g140h_2 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', 
    
    '14N-1H3__CoYuTe', 
    '1H-12C-14N__Harris', 
    '1H2-32S__AYT2', 
    
    '56Fe-1H__MoLLIST', 
]
line_species_g140h_2_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', 
    
    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 
]

line_species_g235h_1 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', '12C-18O__HITEMP', 

    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]
line_species_g235h_1_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', 
    
    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]

line_species_g235h_2 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', '12C-18O__HITEMP', 
    '12C-16O2__Dozen', 

    '14N-1H3__CoYuTe', 
    '1H-12C-14N__Harris', 
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]
line_species_g235h_2_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', '12C-18O__HITEMP', 
    '12C-16O2__Dozen', 

    '14N-1H3__CoYuTe', 
    '1H-12C-14N__Harris', 
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]

line_species_g395h_1 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', '13C-1H4__HITRAN2024', '12C-1H3-2H__HITRAN2024', 

    '14N-1H3__CoYuTe', 
    '1H-12C-14N__Harris',
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]
line_species_g395h_1_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', '13C-1H4__HITRAN2024', '12C-1H3-2H__HITRAN2024', 

    '14N-1H3__CoYuTe', 
    '1H-12C-14N__Harris',
    '1H2-32S__AYT2', 
    '1H-19F__Coxon-Hajig',
]

line_species_g395h_2 = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', '13C-1H4__HITRAN2024', '12C-1H3-2H__HITRAN2024', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', '12C-18O__HITEMP', '12C-17O__HITEMP', 
    '12C-16O2__Dozen', '13C-16O2__Dozen', '12C-16O-18O__Dozen', 

    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 

    '28Si-16O__SiOUVenIR', 
]
line_species_g395h_2_cld = [
    '1H2-16O__POKAZATEL', '1H2-18O__HotWat78', '1H2-17O__HotWat78', '1H-2H-16O__VTT', 
    '12C-1H4__MM', '13C-1H4__HITRAN2024', '12C-1H3-2H__HITRAN2024', 
    '12C-16O__HITEMP', '13C-16O__HITEMP', '12C-18O__HITEMP', '12C-17O__HITEMP', 
    '12C-16O2__Dozen', '13C-16O2__Dozen', '12C-16O-18O__Dozen', 

    '14N-1H3__CoYuTe', 
    '1H2-32S__AYT2', 

    '28Si-16O__SiOUVenIR', 
]

line_species = list(np.unique(
    line_species_g140h_1 + line_species_g140h_2 + 
    line_species_g235h_1 + line_species_g235h_2 + 
    line_species_g395h_1 + line_species_g395h_2
))
chem_kwargs = dict(
    shared_between_m_set = True,
    chem_mode = 'fastchem', 
    line_species = line_species, 

    abundance_file='/home/sdregt/fastchem/input/element_abundances/asplund_2021_simplified.dat', 
    gas_data_file='/home/sdregt/fastchem/input/logK/logK_simplified.dat', 
    cond_data_file='/home/sdregt/fastchem/input/logK/logK_condensates_simplified.dat', 
    use_rainout_cond=True, 
    min_temperature=200.,
)

cloud_kwargs = dict(
    shared_between_m_set = False,
    cloud_mode = 'gray', 
)

rotation_kwargs = dict(
    shared_between_m_set = True,
    rotation_mode = 'convolve', 
)

pRT_Radtrans_kwargs = dict(
    g140h_1_clr = dict(line_species=line_species_g140h_1, line_by_line_opacity_sampling=9), 
    g140h_2_clr = dict(line_species=line_species_g140h_2, line_by_line_opacity_sampling=9), 
    g235h_1_clr = dict(line_species=line_species_g235h_1, line_by_line_opacity_sampling=10),
    g235h_2_clr = dict(line_species=line_species_g235h_2, line_by_line_opacity_sampling=9),
    g395h_1_clr = dict(line_species=line_species_g395h_1, line_by_line_opacity_sampling=11), 
    g395h_2_clr = dict(line_species=line_species_g395h_2, line_by_line_opacity_sampling=11), 

    g140h_1_cld = dict(line_species=line_species_g140h_1_cld, line_by_line_opacity_sampling=9),
    g140h_2_cld = dict(line_species=line_species_g140h_2_cld, line_by_line_opacity_sampling=9),
    g235h_1_cld = dict(line_species=line_species_g235h_1_cld, line_by_line_opacity_sampling=10),
    g235h_2_cld = dict(line_species=line_species_g235h_2_cld, line_by_line_opacity_sampling=9),
    g395h_1_cld = dict(line_species=line_species_g395h_1_cld, line_by_line_opacity_sampling=11),
    g395h_2_cld = dict(line_species=line_species_g395h_2_cld, line_by_line_opacity_sampling=11),

    rayleigh_species           = ['H2','He'],
    gas_continuum_contributors = ['H2-H2','H2-He'],

    line_opacity_mode             = 'lbl',
    scattering_in_emission        = True, 

    pRT_input_data_path = '/projects/0/prjs1096/pRT3/input_data', 

    temperature_range = [400.,2500.], 
    log_P_range       = [-4.,2.], 
)

####################################################################################
# Log-likelihood, covariance keyword-arguments
####################################################################################

loglike_kwargs = dict(
    scale_flux = False, 
    scale_err = False, 
    sum_model_settings = True, 
)

cov_kwargs = dict(
    trunc_dist = 5, # For Matern, 4.16 would be equivalent to 3*sigma
    scale_amp  = True,  
    max_separation = 5 * 10**free_params.get('log_l', [None,[None,np.inf]])[1][1], 
    kernel_mode = None, separation_mode = 'velocity', 
    inflation_mode = 'add', 
)

all_model_kwargs = dict(
    PT_kwargs=PT_kwargs, 
    chem_kwargs=chem_kwargs, 
    cloud_kwargs=cloud_kwargs, 
    rotation_kwargs=rotation_kwargs,
    pRT_Radtrans_kwargs=pRT_Radtrans_kwargs, 

    cov_kwargs=cov_kwargs, 
    loglike_kwargs=loglike_kwargs,

    model_settings_linked=model_settings_linked, 
    model_settings_to_sum=model_settings_to_sum,
)

####################################################################################
# Multinest parameters
####################################################################################

pymultinest_kwargs = dict(
    verbose = True, 

    const_efficiency_mode = True, 
    sampling_efficiency   = 0.05, 
    evidence_tolerance    = 0.5, 
    n_live_points         = 1000, 
    n_iter_before_update  = 200, 
)