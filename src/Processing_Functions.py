# Libraries for simulated data processing
import platform
import pandas as pd
from pandas import read_csv
import os
import glob
import numpy as np
from datetime import date
from matplotlib import pyplot
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

import sys
from pathlib import Path
import io


#--------------- Function 1: paths utilizer-------------------------------------------------------------------------------------

def get_correct_path(path):
    """
    Adjusts file paths based on the operating system.
    """
    current_os = platform.system()
    
    # Adjust for Windows
    if current_os == 'Windows':
        path = path.replace('/', '\\')
    # Adjust for Linux/macOS
    else:
        path = path.replace('\\', '/')
    
    return path


#--------------- Function 2-------------------------------------------------------------------------------------
def read_dat(path_input_files, par):
    #---- Directory for data ready to be converted
    input_file_dat = get_correct_path(fr"{path_input_files}\{par}_out.dat")

    #---- Read converted data directly as a DataFrame
    with open(input_file_dat, 'r') as dat_file:
        data = []
        for row in dat_file:
            row = [value.strip() for value in row.split('|')]
            data.append(','.join(row))

    df = pd.read_csv(io.StringIO('\n'.join(data)))

    confirm = f"Conversion for: {os.path.basename(input_file_dat)[:-8]} is done!!!"
    print(confirm)

    return df

# Function for converting .dat file to .csv
def dat_to_csv(path_input_files, par_file_names):
    create_directory = os.makedirs(get_correct_path(fr"{path_input_files}\Converted"))
    for par in par_file_names:
        #---- directory for data ready to be converted
        input_file_dat = get_correct_path(fr"{path_input_files}\{par}_out.dat")
        #---- directory for converted data
        output_file_csv = get_correct_path(fr"{path_input_files}\Converted\{par}_out.csv")
        with open(input_file_dat, 'r') as dat_file:
            with open(output_file_csv, 'w', newline='') as csv_file:
                for row in dat_file:
                    row = [value.strip() for value in row.split('|')]
                    csv_file.write(','.join(row) + '\n')
                confirm = f"Coversion for: {os.path.basename(input_file_dat)[:-8]} is done!!!"
                print(confirm)
    return




#---------------- Function 3-----------------------------------------------------------------------------------

    """
The following inputs are required for this function:

(1) par_names: a list of the parameter names, as exactly written in the configuration file or outputs folder of the model
    ["T", "S", "rho","co2","CAR_ch4","NN","nuh", "nus", "LateralInput","DiffHeatFlux","AdvHeatFlux","DiffSaltFlux","AdvSaltFlux","Tr","HeavyOxygen","Deuterium","He","Ne","Ar","Kr"]
(2) csv_path: a path for the files.csv is required, the data format should only be the ones initially converted by the first function 'dat_to_csv'.
(3) extract_iteration : list for specific data (use temporal column entries, e.g, [128700, ..., ...]) can be a single or multiple elements and a specific range.
(4) extract_range : according the "extract_iteration" variable confirm (True/False) whether given list above is for a range or not.
(5) extract_range_mean : if you want to extract an averaged range of data tune this variable to be "True" or if not "False".
(6) save_data: tune it to be "True" or "False" if you want to save csv files of processed data.
(6) display_data : tune it to be "True" or "False" if you want to display the both non-processed and processed data.
#for par_name in specific_par_file_names:

------------------Call the function
result1 = extraction_based_function(csv_path, par_names, extract_iteration, extract_range, extract_range_mean, save_data, display_data)
print and only see the possible processed data
display(result1)

    """


def extraction_based_function(csv_path, par_names, extract_iteration, extract_range, extract_range_mean, save_data, display_data, is_old_model=False):
    if save_data:
        if len(extract_iteration) == 1:
            new_directory_path = os.makedirs(get_correct_path(fr"{csv_path}\Extracted_{extract_iteration[0]}"))
        elif extract_range == True:
            new_directory_path = os.makedirs(get_correct_path(fr"{csv_path}\Extracted_range_{extract_iteration[0]}-{extract_iteration[-1]}"))
        else:
            new_directory_path = os.makedirs(get_correct_path(fr"{csv_path}\Extracted_{extract_iteration[0]}-{extract_iteration[-1]}"))
    
    extracted_lst = []
    
    for par_name in par_names:
        DATA_1 = pd.read_csv(get_correct_path(fr"{csv_path}\{par_name}_out.csv"))
        data_temporal_resolution = round(DATA_1.iloc[1,0] - DATA_1.iloc[0,0])
        
        if display_data:
            print(f"Data head for {par_name} is displayed below:")
            display(DATA_1.head())
    
        if not extract_range:
            each_par_lst = []
            for item in extract_iteration:
                if is_old_model:
                    extract_data = DATA_1[round(DATA_1['Unnamed: 0']) == item]
                else:
                    extract_data = DATA_1[round(DATA_1['Datetime']) == item]

                each_par_lst.append(extract_data)
            conc_data = pd.concat(each_par_lst, axis=0)
            extracted_lst.append(conc_data)
       
        if extract_range:
            if is_old_model:
                extract_data = DATA_1[(DATA_1['Unnamed: 0'] >= extract_iteration[0]) & (DATA_1['Unnamed: 0'] <= extract_iteration[1])]
            else:  
                extract_data = DATA_1[(DATA_1['Datetime'] >= extract_iteration[0]) & (DATA_1['Datetime'] <= extract_iteration[1])]  
            ex_data_mean = pd.DataFrame(extract_data.mean(axis = 0), columns =[f"{par_name}_{extract_iteration[0]}-{extract_iteration[1]}"]) 
            if not extract_range_mean:
                extracted_lst.append(extract_data)
            else:
                extracted_lst.append(ex_data_mean) 
    
                
    if extract_range and not extract_range_mean: 
        for i in range(len(extracted_lst)):
            df_i = extracted_lst[i].T
            cover_range = np.arange(extract_iteration[0], extract_iteration[-1]+data_temporal_resolution, data_temporal_resolution)
            col_names = [f"{par_names[i]}_{j}" for j in cover_range]
            df_i.columns = col_names
            final_extracted_data = ((df_i[1:]).iloc[::-1]).reset_index().rename(columns={"index":"Depth"})
            if save_data:
                final_extracted_data.to_csv(get_correct_path(fr"{csv_path}\Extracted_range_{extract_iteration[0]}-{extract_iteration[-1]}\{par_names[i]}_data.csv"), index = False, sep = ",")
                #final_extracted_data.to_excel(get_correct_path(fr"{csv_path}\Extracted_range_{extract_iteration[0]}-{extract_iteration[-1]}\{par_names[i]}_data.xlsx"), index = False, engine='openpyxl')
                    
    if extract_range and extract_range_mean:
        concatnate_extracted_data = pd.concat(extracted_lst, axis=1)
        final_extracted_data = ((concatnate_extracted_data[1:]).iloc[::-1]).reset_index().rename(columns={"index":"Depth"})
        if save_data:
            final_extracted_data.to_csv(get_correct_path(fr"{csv_path}\Extracted_range_{extract_iteration[0]}-{extract_iteration[-1]}\data_aver_{extract_iteration[0]}-{extract_iteration[-1]}.csv"), index = False, sep = ",")
            #final_extracted_data.to_excel(get_correct_path(fr"{csv_path}\Extracted_range_{extract_iteration[0]}-{extract_iteration[-1]}\data_aver_{extract_iteration[0]}-{extract_iteration[-1]}.xlsx"), index = False, engine='openpyxl')

    if len(extract_iteration) == 1:
        df = pd.concat(extracted_lst, axis=0)
        df = df.T
        col_names = [f"{par_name}_{extract_iteration[0]}" for par_name in par_names]
        df.columns = col_names
        final_extracted_data = ((df[1:]).iloc[::-1]).reset_index().rename(columns={"index":"Depth"})
        if save_data:
            final_extracted_data.to_csv(get_correct_path(fr"{csv_path}\Extracted_{extract_iteration[0]}\Ex_data_{extract_iteration[0]}.csv"), index = False, encoding='utf-8')
            
    if (extract_range == False) and (len(extract_iteration) != 1):
        for i in range(len(extracted_lst)):
            df_i = extracted_lst[i].T
            col_names = [f"{par_names[i]}_{j}" for j in extract_iteration]
            df_i.columns = col_names
            final_extracted_data = ((df_i[1:]).iloc[::-1]).reset_index().rename(columns={"index":"Depth"})
            if save_data:
                final_extracted_data.to_csv(get_correct_path(fr"{csv_path}\Extracted_{extract_iteration[0]}-{extract_iteration[-1]}\{par_names[i]}_data.csv"), index = False, sep = ",")
                #final_extracted_data.to_excel(get_correct_path(fr"{csv_path}\Extracted_{extract_iteration[0]}-{extract_iteration[-1]}\{par_names[i]}_data.xlsx"), index = False, engine='openpyxl')

    return final_extracted_data


#---------------- Function 4------------------------------------------------------------------------------------
"""
Under this function, the simulated data can be processed, averaged, and saved with respect to the user choice. The following inputs are required for the function to do so:
(1) par_names: a list of the parameter names, as exactly written in the configuration file or outputs folder of the model
    ["T", "S", "rho","co2","CAR_ch4","NN","nuh", "nus", "LateralInput","DiffHeatFlux","AdvHeatFlux","DiffSaltFlux","AdvSaltFlux","Tr","HeavyOxygen","Deuterium","He","Ne","Ar","Kr"]
(2) csv_path: a path for the files.csv is required, the data format should only be the ones initially converted by the first function 'dat_to_csv'.
(3) after_time_iterations: this is a repetitive period to perform the average to occur after given iterations based on the model temporal resolution.
     eg: 36 or 37 with 10 days resolution, means average after 1 year
(4) average_period: this is the time for how long you would like to compute the average in days starting with the initials one. Eg, 365 means annual mean.
(5) save_data: tune it "True" or "False" if you want to save csv files of processed and averaged data.
(6) display_data = tune it "True" or "False" if you want to display the both non-processed, and processed and averaged data.

"""

def period_mean_based_simulation(csv_path, par_names, after_time_iterations, av_time_snapshot, save_data, display_data):
    if save_data:
            new_directory_path = os.makedirs(fr"{csv_path}\Averaged_After{after_time_iterations}_Av{av_time_snapshot}")
    dataset_lst = []
    
    for par_name in par_names:
        DATA_1 = pd.read_csv(fr"{csv_path}\{par_name}_out.csv")
        temporal_resolution = DATA_1.iloc[1,0] - DATA_1.iloc[0,0]
        
        if display_data:
            print(f"Data head for {par_name} is displayed below:")
            display(DATA_1.head())
        time_frequency =   temporal_resolution * after_time_iterations 
        Iterations = int((DATA_1.iloc[-1,0] - DATA_1.iloc[0,0]) / time_frequency)
        DATA_yrs_mean = []
        From_days = DATA_1.iloc[0,0]
        
        for i in range(Iterations + 1):
            DATA_yrs_i = DATA_1[(DATA_1['Unnamed: 0'] >= From_days) & (DATA_1['Unnamed: 0'] < (From_days + av_time_snapshot))]
            DATA_yrs_mean_i = pd.DataFrame(DATA_yrs_i.mean(axis = 0), columns =[f"{par_name}_{i}_av_period"])  
            DATA_yrs_mean.append(DATA_yrs_mean_i)
            From_days += time_frequency
        concatnated_data = pd.concat(DATA_yrs_mean, axis=1)
        final_dataset = (((concatnated_data[1:]).iloc[::-1]).reset_index().rename(columns={"index":"Depth"}))
        
        if display_data:
            print(f"Averaged on:{[concatnated_data.iloc[0][i] for i in range(len(DATA_yrs_mean))]} data head for {par_name} is displayed below:")
            display(final_dataset.head())
        if save_data:
            final_dataset.to_csv(fr"{csv_path}\Averaged_After{after_time_iterations}_Av{av_time_snapshot}\{par_name}_aver.csv", index = False, sep = ",")
            
        dataset_lst.append(final_dataset)
    print(f"Simulated temporal resolution: {temporal_resolution}")
    if not display_data:
        print(f"Averaged data corresponding temporal iterations:{[concatnated_data.iloc[0][i] for i in range(len(DATA_yrs_mean))]}")
    print(f"The outputs are saved as a list of datasets, respecting the initial given order:{par_names}")
    return dataset_lst

#---------------- Function 5------------------------------------------------------------------------------------
"""
Under this function, the simulated or observational data can be averaged to a specific depth resoltion way forward to preparing K-S model intial conditions. The following inputs are required:
(1) excel_file_path: the path for file.xlsx (currently is only the one to be processed since can easily be transformed into .dat format)
(2) excel_file_name: file name without extension in single or double quotes
(3) depth_res: depth resolution (positive or negative based on the signs of the depth column values)
(4) depth_column_name: depth column header name as written in the file.xlsx (eg, = "Depth")
(5) save_excel_file: choose "True" or "False" if you want to save the processed data as excel file or not, respectively.

"""

def depth_resolution_average(excel_file_path, file_name, res, depth_column_name, save_the_file):
    dataset = pd.read_excel(fr"{excel_file_path}/{file_name}.xlsx")
    #dataset = dataset.apply(pd.to_numeric, errors='coerce')

    if res < 0:
        depth_bins = np.arange(0, -1*dataset[depth_column_name].min() - res, -res)
        desired_column = -1*dataset[depth_column_name]
    else:
        depth_bins = np.arange(0, dataset[depth_column_name].max() + res, res)
        desired_column = dataset[depth_column_name]

    dataset['Depth_Binned'] = pd.cut(desired_column, bins=depth_bins, labels=depth_bins[:-1], right=False).astype(float)

    averaged_data = dataset.groupby('Depth_Binned').mean().reset_index()
    averaged_data_final = averaged_data.drop(depth_column_name, axis =1)
    if res < 0:
        averaged_data_final['Depth_Binned'] = -1 * averaged_data_final['Depth_Binned']
        
    if save_the_file == True:
        averaged_data_final.to_excel(fr"{excel_file_path}/{file_name}_{res}m.xlsx", index = False)
        result = averaged_data_final
    else:
        result = averaged_data_final
    return result

#---------------- Function 6: Vapor pressure computation------------------------------------------------------------------------------------

"""
Under this function, the ISIMIP data can be use to compute vapor pressure for the model meteo-forcing. The following inputs are required for the function to do so:
(1) dataset_path: path for the ISIMIP csv file that contains air pressure and specific humidity 
             
(2) csv_file: csv file name with extention.
         (eg, "20crv3_historical_obsclim_kivu_daily_1901_2015.csv")

(3) pressure_col_name: air pressure column name (in Pa) as written in the cvs file.
                  (eg, "ps")
                  
(3) specific_humidity_col_name: specific humidity column name as written in the cvs file.
                           (eg, "huss")

(4) display_output = tune it "True" or "False" if you want to display the dataframe with computed vapor pressure.

(5) save_data: tune it "True" or "False" if you want to save csv file.

"""

def compute_vapor_pressure(dataset_path, csv_file, starting_y_m_d, pressure_col_name, specific_humidity_col_name, display_output, save_csv, save_forcing_dat):
    
    df = pd.read_csv(fr"{dataset_path}\\{csv_file}")
    
    # Calculate the difference in days between the two dates
    ref_date = date(1660, 1, 1)
    starting_date = date(starting_y_m_d[0], starting_y_m_d[1], starting_y_m_d[2])
    starting_date_in_days = (starting_date - ref_date).days + 1
    
    vapor_pressure = (df[f"{specific_humidity_col_name}"] * df[f"{pressure_col_name}"]) / (df[f"{specific_humidity_col_name}"] * (1 - 0.622) + 0.622)
    
    df["vap [mbar]"] = vapor_pressure / 100
    df["Tair [°C]"] = df["tas"] - 273.15
    df["Time [d]"] = range(starting_date_in_days, starting_date_in_days + len(df), 1)
    # for one speed component to be zero
    df["v [m/s]"] = df["sfcwind"] * 0
    
    if display_output:
        print("Displayed dataset with new vapor pressure computed added coulmn:")
        display(df)
        
    if save_csv:
        df.to_csv(fr"{dataset_path}\saved_data_with_vapor_pressure.csv", index = False)
    if save_forcing_dat:
        df = df[["Time [d]", "sfcwind", "v [m/s]", "Tair [°C]", "rsds", "vap [mbar]", "rlds"]]
        df = df.rename(columns = {"sfcwind": "u [m/s]", "rsds": "sol [W m-2]", "rlds": "Longwave [W m-2]"})
        df.to_csv(fr"{dataset_path}\KS_meteo_forcing_data.dat", sep = "\t", index=False)
        
    return df

#------------- Function 7: for profile plots-------------------------------------------------------------------------------------------------

def plot_profiles(data, with_initial_condition=False, is_T=False, is_S=False, is_rho=False, is_NN=False, is_nuh=False, is_nus=False, is_ch4=False, is_co2=False, is_CAR_dic=False, is_CAR_pH=False, is_nug=False, is_num=False, 
                  is_nuh_without_log=False, is_VertVel=False, is_DiffHeatFlux=False, log_scale=False, custom_legends=[]):#, is_Tr): # tune it ON in case of tracer
    
    fig, ax = plt.subplots(figsize=(4,5.5))
    
    if is_T:
        colname = "T"
        x_label = 'T ($^\circ$C)'
        plot_title = "Temperature"
        
    if is_S:
        colname = "S"
        x_label = 'S (kg/m$^3$)'
        plot_title = "Salinity"
        
    if is_rho:
        colname = "rho"
        x_label = r'$\rho$ (kg/m$^3$)'
        plot_title = "Density"
    
    if is_NN:
        colname = "NN"
        if log_scale==True:
            x_label = 'log(N$^2$)'
        else:
            x_label = 'N$^2$ (s$^{-2}$)'
        plot_title = "Stability"
    #if is_Tr:
        #colname = "Tr"
        #x_label = "Bq/m$^3$"
        #plot_title = "Radium"
        #obs_data = [360, 1197, 1106, 994, 1995, 2096] # Ra-226 in dpm/m3
        #inflow_depth = [-40, -160, -290, -320, -350, -400]
        #ax.plot(np.array(obs_data) / 60, inflow_depth, linestyle = "", marker = "o", label= "Observation", color= "black") # in Bq/m3

    if is_nuh:
        colname = "nuh"
        x_label = "log10(KT)"
        plot_title = "Temperature diffusivity"

    if is_nuh_without_log:
        colname = "nuh"
        x_label = "K$_T$ [m$^2$ / s]"
        plot_title = "Apparent diffusivity [T]"

    if is_nus:
        colname = "nus"
        x_label = "log10(KS)"
        plot_title = "Salinity diffusivity"

    if is_nug:
        colname = "nug"
        x_label = "log10(KG)"
        plot_title = "Gas diffusivity"
    
    if is_num:
        colname = "num"
        x_label = "log10(KM)"
        plot_title = "Momentum diffusivity"
    
    if is_DiffHeatFlux:
        colname = "DiffHeatFlux"
        x_label = "F$_h$ [W / m$^2$]"
        plot_title = "Diffusive Flux"
    
    if is_ch4:
        colname = "CAR_ch4"
        x_label = "CH$_4$(mol/m$^3$)"
        plot_title = "Methane"

    if is_co2:
        colname = "CAR_CO2"
        x_label = "CO$_2$(mol/m$^3$)"
        plot_title = "Carbon dioxide"
    
    if is_CAR_dic:
        colname = "CAR_dic"
        x_label = "DIC(mol/m$^3$)"
        plot_title = "DI Carbon"
    
    if is_CAR_pH:
        colname = "CAR_pH"
        x_label = "pH$"#(mol/m$^3$)"
        plot_title = "pH"

    if is_VertVel:
        colname = "VertVel"
        x_label = "W [m / s]"
        plot_title = "Verical Velocity"
    
    if with_initial_condition:
        path_IC = Path.cwd().parent / "existing_profiles"
        # Add to sys.path if you're going to import Python modules from there (optional in this case)
        sys.path.append(str(path_IC))
        IC_Tietze_1975 = pd.read_excel(path_IC / "Tietze_digitized_temperature_1975.xlsx")
        IC_Ross_2013 = pd.read_excel(path_IC / "Ross_2011.xlsx")
        T_db_profiles = pd.read_excel(path_IC /"T_1975_2002_2015_295m_avr_2m.xlsx")
        T_db_2015_20012016 = pd.read_excel(path_IC /"T_2015_295m_avr_2016_deepest_profile_2m.xlsx")
        
        #IC_Tietze_1975_sal = pd.read_excel(r"C:\Users\mushimje\Desktop\M_MainFolder\GitSpace\Project_part_1\IC_preparations\Tietze_1975_digitized_data\Cond_to_Sal\Digitized_Tietze_1975_cond_to_salin_profiles.xlsx")
        if is_T:
            ax.plot(IC_Tietze_1975["Temperature_C"], -IC_Tietze_1975["Depth_m"], label= 'Tietze (1975)', color= "black", linestyle = "-")
            #ax.plot(IC_Ross_2013["T [°C]"], -IC_Ross_2013["Depth [m]"], label= 'Ross (2011)', color= "black", linestyle = "--")
            #ax.plot(T_db_profiles["Temp_2015"], T_db_profiles["Depth_Binned"], label= 'Obs (2015)', color= "purple", linestyle = "--")
            ax.plot(T_db_2015_20012016["temp_avr_2015_20012016"], T_db_2015_20012016["Depth_Binned"], label= 'Obs (2015)', color= "purple", linestyle = "--")
        #if is_S:
            #ax.plot(IC_Tietze_1975_sal["Salinity"], -IC_Tietze_1975_sal["Depth_m"], label= 'Tietze (1975)', color= "black", linestyle = "-")
        
    data_columns = [col[len(colname) + 1 : ] for col in data.columns[1:]]    
    colors = [ 'green', 'orange','blue', 'purple', 'red', 'yellow', "brown", "tab:olive", "tab:pink", "tab:cyan"]
    #colors = ['orange','green', 'blue', 'yellow','red']
    if len(custom_legends) > 0:
        legend_labels = custom_legends
    else:
        #legend_labels = ["IC", "100 years", "200 years", "300 years", "400 years", "500 years"]
        legend_labels = ["100 years", "200 years", "300 years", "400 years", "500 years"]
    #legend_labels = ["100 years", "200 years", "300 years", "400 years", "500 years"]
    
    for column_item, color_item, legend_item  in zip(data_columns, colors, legend_labels):
        if is_nuh == True or is_nus == True or is_nug == True or is_num == True or (is_NN==True and log_scale==True):
            ax.plot(np.log10(data[f"{colname}_{column_item}"]), -data["Depth"], label= f'{legend_item}', color= color_item)
        elif is_ch4 == True or is_co2 == True or is_CAR_dic==True:
            ax.plot(np.multiply(data[f"{colname}_{column_item}"], 1e-3), -data["Depth"], label= f'{legend_item}', color= color_item)
        else:
            ax.plot(data[f"{colname}_{column_item}"], -data["Depth"], label= f'{legend_item}', color= color_item)
    


    plt.ylim(0, 490)
    ax = plt.gca()
    ax.invert_yaxis()
    

    plt.xlabel(x_label, fontweight='bold')
    
    plt.ylabel("Depth (m)", fontweight='bold')
        
    #ax.set_yticks([0, -50, -100, -150, -200, -250, -300, -350, -400, -450])
    ax.set_yticks([0, 50, 100, 150, 200, 250, 300, 350, 400, 450])
    plt.legend()
    plt.title(plot_title, fontweight = 'bold', fontsize = 14)
    plt.grid(True, color='gray', linestyle='--', linewidth=0.5, alpha=0.3)
    #plt.savefig('/home/modeste/Desktop/Fortran/Steady_ch4/Results/CH4_BL.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return


# Function 8: for contour plots -----------------------------------------------------------------------------------------

def plot_contour(data, is_T = False, is_TKE = False, is_EPS = False, is_LateralInput = False, is_TRC_tr1 = False, is_Tr = False, is_nuh = False, is_Temp_in=False, custom_info=None):
    
    #dy = 126384 # for 500 or 1000 years simulations
    dy = 108476  # for simulations from 1975 to 2015
    # Tracers
    if is_TRC_tr1 or is_Tr:
        data = data.apply(pd.to_numeric, errors = "coerce")
        Z = data.iloc[:, 2:].values
        if is_TRC_tr1:
            data_label = "TRC (TU)"
            plot_title = "Tracer (TRC_tr1)"
        if is_Tr:
            data_label = "Ra (Bq)"
            plot_title = "Radium"

    #TKE and EPS
    if is_TKE or is_EPS:
        data_values = data.iloc[:, 2:].values
        Z = np.log10(data_values) 
        if is_TKE:
            data_label = "Log TKE (j/kg)"
            plot_title = "Turbulence kinetic energy"
        if is_EPS:
            data_label = "Log EPS (W/kg)"
            plot_title = "Dissipation TKE"
    # temperature        
    if is_T:
        #Z = data.iloc[:, 2:].values
        Z = data.iloc[:, 1:].values # allowing from -6o m up to the surface without jumping NaN
        data_label = "T ($^\circ$C)"
        plot_title = "Temperature"
    # Lateral input / vertical heat flux    
    if is_LateralInput:
        Z = data.iloc[:, 1:].values
        if custom_info !=None:
            data_label = f"{custom_info[0]}"
            plot_title = f"{custom_info[1]}"
        else:
            data_label = "Lateral Input [m$^{3}$/s]"
            plot_title = "Lateral input"

    # Inflows temperature   
    if is_Temp_in:
        Z = data.iloc[:, 1:].values
        data_label = "Tin [$^\circ$C m$^{3}$/s]"
        plot_title = "Inflows' Temperature"

    if is_nuh:
        #Z = data.iloc[:, 2:].values
        Z = np.log10(data.iloc[:, 1:].values) # allowing from -6o m up to the surface without jumping NaN
        data_label = "Log(KT)"
        plot_title = "Temperature Diffusivity"
        
    time = data.iloc[:, 0].values 
    #depths = pd.to_numeric(data.columns[2:], errors='coerce') # works for over all dataset
    depths = pd.to_numeric(data.columns[1:], errors='coerce') # without jumping NaN

    plt.figure(figsize=(20, 8))
    cp = plt.contourf(time, -1*depths, Z.T, levels=50, cmap='viridis', extend='both')
    plt.gca().invert_yaxis()

    cbar = plt.colorbar(cp)
    cbar.set_label(data_label)
    
    #y_ticks = np.arange(-480, 0, 20)  # For example, from 0 to 5 with a step of 1
    #y_ticks = np.arange(0, 61, 10)
    #plt.yticks(y_ticks)

    #x_ticks = np.arange(0, np.round((max(time) - min(time))/365), np.round((max(time) - min(time))/36500))  # For example, from 0 to 5 with a step of 1
    x_ticks = np.arange(0, np.round((max(time) - min(time))/365), np.round((max(time) - min(time))/3650)) 
    #tick_positions = [dy+100 * 365, dy+200 * 365, dy+300 * 365, dy+400 * 365, dy+500 * 365, dy+600 * 365, dy+700 * 365, dy+800 * 365, dy+900 * 365, dy+1000 * 365]
    tick_positions = []
    for i_tick in x_ticks:
        tick_positions.append(dy + i_tick*365)
    #tick_labels = ['100', '200', '300', '400', '500', '600', '700', '800', '900', '1000']
    tick_labels = ['1975', '1980', '1985', '1990', '1995', '2000', '2005', '2010', '2015', '2020']#, '2005', '2010', '2015', '2020', '2025']

    # Set custom ticks and labels
    #plt.xticks(tick_positions, tick_labels)
    #x_ticks = np.arange(1975, 216, 40)
    #plt.xticks(x_ticks)

    #plt.xlabel('Time (days)')
    plt.xlabel("Time")
    plt.ylabel('Depth (m)')

    plt.title(plot_title)
    plt.show()
    
    return 

# Function 9: for updating inflows  -----------------------------------------------------------------------------------------

"""
folder_path = "/storage/lakekivu/1D_Model/Simulators/Kivu-Simstrat-2/scenarios/AED2_inflow_ch4inflow"
new_depths = [-430, -400, -330, -263, -253, -190, -485, -195, -195, -90, -90, -7, -7, 0]
update_inflow_folder(folder_path, new_depths)
"""

def update_inflow_file(file_path, new_depths):
    """
    Replace values in the third row (inflow depths) of a .dat file with new values.

    Parameters:
        file_path (str): Path to the .dat file to update.
        new_depths (list of float): List of new depth values to replace the original depths in the third row.
    """
    # Read the file content
    with open(file_path, 'r') as file:
        lines = file.readlines()
    
    # Identify the row to update (third row, index 2)
    target_row = lines[2].strip().split()
    
    # Update only the depth values (exclude the first column)
    if len(new_depths) == len(target_row) - 1:
        # Maintain the first column (-1) and update the rest with new_depths
        updated_row = [target_row[0]] + [str(depth) for depth in new_depths]
        lines[2] = ' '.join(updated_row) + '\n'
    else:
        print("Error: The new depths list does not match the number of depth values in the row.")
        return
    
    # Write the updated content back to the file
    with open(file_path, 'w') as file:
        file.writelines(lines)
    print(f"Updated {file_path} successfully.")

def update_inflow_folder(folder_path, new_depths):
    """
    Update the inflow depths for all .dat files in a folder.

    Parameters:
        folder_path (str): Path to the folder containing .dat files to update.
        new_depths (list of float): List of new depth values to replace in each file's third row.
    """
    for filename in os.listdir(folder_path):
        if filename.endswith(".dat"):
            file_path = os.path.join(folder_path, filename)
            update_inflow_file(file_path, new_depths)
    print("Batch update complete.")

# Function 10: for updating T inflows for calibration--------------------------------------------------------------------------

def update_tin_dat_from_par():
    """
    Updates the Tin.dat file based on the parameters in the file.par JSON file.

    Args:
        par_file_path (str): Path to the file.par JSON file.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))  # Directory of the script
    par_file_path = os.path.join(script_dir, 'config_files', 'file.par')
    print(f"Path to file.par: {par_file_path}")
    #par_file_path = r'config_files\file.par'
    try:
        # Step 1: Read the file.par JSON file
        with open(par_file_path, 'r') as par_file:
            config = json.load(par_file)

        # Step 2: Extract relevant paths and parameters
        input_paths = config.get("Input", {})
        model_parameters = config.get("ModelParameters", {})

        tin_dat_path = input_paths.get("Inflow temperature")
        tin_dat_path = os.path.abspath(tin_dat_path)
        print(f"Path to Tin.dat: {tin_dat_path}")
        if not tin_dat_path:
            raise ValueError("Path to Tin.dat file is not provided in 'Input'.")
        
        # Filter T_i_j parameters from model_parameters
        t_ij_parameters = {key: value for key, value in model_parameters.items() if key.startswith("T_")}

        # Check if there are T_i_j parameters
        if not t_ij_parameters:
            print("No T_i_j parameters found in 'ModelParameters'. No updates will be made.")
            return

        # Step 3: Read the Tin.dat file
        with open(tin_dat_path, 'r') as tin_file:
            lines = tin_file.readlines()

        # Parse the header and data rows
        header = lines[:3]  # Assume the first three rows are header
        t4_row = list(map(float, lines[-2].split()))
        t5_row = list(map(float, lines[-1].split()))

        # Step 4: Update the rows based on T_i_j parameters
        for key, value in t_ij_parameters.items():
            _, i, j = key.split('_')
            i, j = int(i), int(j)

            # Ensure T_4_j and T_5_j are updated equally
            if i == 4:
                t4_row[j] = value
                t5_row[j] = value
            elif i == 5:
                t4_row[j] = value
                t5_row[j] = value

        # Step 5: Write updated data back to Tin.dat
        with open(tin_dat_path, 'w') as tin_file:
            # Write the header
            for line in header:
                tin_file.write(line)
            # Write the updated rows
            tin_file.write(' '.join(map(str, t4_row)) + '\n')
            tin_file.write(' '.join(map(str, t5_row)) + '\n')

        print(f"Tin.dat file successfully updated at {tin_dat_path}.")
    
    except Exception as e:
        print(f"An error occurred: {e}")


#------ Function 11: plot timeseries data ------------------------------------------------------
def plot_timeseries(x_colum_data, y_column_data, x_label_name="X-axis", y_label_name="Y-axis", plot_title = "Timeseries", curve_color = "green"):
    plt.plot(x_colum_data, y_column_data, color=f"{curve_color}")
    plt.xlabel(f"{x_label_name}")
    plt.ylabel(f"{y_label_name}")
    plt.title(f"{plot_title}")
    return